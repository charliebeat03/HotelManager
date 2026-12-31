from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

from ...db import pool


SESSION_HOURS = 8
MAX_LOGIN_ATTEMPTS = 5
LOCK_MINUTES = 15


class AuthError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=64)
    return "scrypt$16384$8$1$" + base64.b64encode(salt).decode() + "$" + base64.b64encode(digest).decode()


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, n, r, p, salt_text, digest_text = encoded.split("$", 5)
        if algorithm != "scrypt":
            return False
        salt = base64.b64decode(salt_text, validate=True)
        expected = base64.b64decode(digest_text, validate=True)
        actual = hashlib.scrypt(
            password.encode("utf-8"), salt=salt,
            n=int(n), r=int(r), p=int(p), dklen=len(expected),
        )
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _set_hotel_context(conn, hotel_ids: list[int]) -> None:
    value = ",".join(str(item) for item in hotel_ids)
    conn.execute("SELECT set_config('app.hotel_ids', %s, true)", (value,))


def _user_read(row: dict) -> dict:
    return {
        "id_usuario": row["id_usuario"],
        "nombre": row["nombre"],
        "email": row["email"],
        "debe_cambiar_password": row["debe_cambiar_password"],
    }


def login(conn, email: str, password: str, ip_hash: str) -> dict:
    normalized = email.strip().lower()
    attempt = conn.execute(
        """
        SELECT intentos, bloqueado_hasta
        FROM auth_login_attempt
        WHERE email_normalizado = %s AND ip_hash = %s
        """,
        (normalized, ip_hash),
    ).fetchone()
    now = datetime.now(timezone.utc)
    if attempt and attempt["bloqueado_hasta"] and attempt["bloqueado_hasta"] > now:
        raise AuthError(429, "Demasiados intentos. Espere 15 minutos antes de volver a intentarlo.")

    user = conn.execute(
        """
        SELECT id_usuario, nombre, email, password_hash, activo, debe_cambiar_password
        FROM usuario WHERE lower(email) = %s
        """,
        (normalized,),
    ).fetchone()
    if user is None or not user["activo"] or not verify_password(password, user["password_hash"]):
        conn.execute(
            """
            INSERT INTO auth_login_attempt
                (email_normalizado, ip_hash, intentos, bloqueado_hasta, actualizado_en)
            VALUES (%s, %s, 1, NULL, now())
            ON CONFLICT (email_normalizado, ip_hash) DO UPDATE
            SET intentos = auth_login_attempt.intentos + 1,
                bloqueado_hasta = CASE
                    WHEN auth_login_attempt.intentos + 1 >= %s
                    THEN now() + (%s * interval '1 minute')
                    ELSE NULL
                END,
                actualizado_en = now()
            """,
            (normalized, ip_hash, MAX_LOGIN_ATTEMPTS, LOCK_MINUTES),
        )
        conn.commit()
        raise AuthError(401, "Correo o contraseña incorrectos.")

    memberships = conn.execute(
        """
        SELECT id_hotel, rol FROM usuario_hotel
        WHERE id_usuario = %s AND activo = true
        ORDER BY id_hotel
        """,
        (user["id_usuario"],),
    ).fetchall()
    if not memberships:
        raise AuthError(403, "La cuenta no tiene hoteles asignados. Contacte con el administrador.")

    all_hotel_ids = [item["id_hotel"] for item in memberships]
    _set_hotel_context(conn, all_hotel_ids)
    hotels = conn.execute(
        "SELECT id_hotel, nombre FROM hotel WHERE id_hotel = ANY(%s)",
        (all_hotel_ids,),
    ).fetchall()
    hotel_names = {item["id_hotel"]: item["nombre"] for item in hotels}
    memberships_data = [
        {"id_hotel": item["id_hotel"], "hotel": hotel_names.get(item["id_hotel"], "Hotel"), "rol": item["rol"]}
        for item in memberships
    ]

    selected_id = memberships_data[0]["id_hotel"]
    selected_role = memberships_data[0]["rol"]
    token = secrets.token_urlsafe(32)
    token_hash = _token_hash(token)
    expires = now + timedelta(hours=SESSION_HOURS)
    conn.execute(
        """
        INSERT INTO sesion_usuario (id_usuario, id_hotel, token_hash, expira_en)
        VALUES (%s, %s, %s, %s)
        """,
        (user["id_usuario"], selected_id, token_hash, expires),
    )
    conn.execute(
        "UPDATE usuario SET ultimo_acceso = now() WHERE id_usuario = %s",
        (user["id_usuario"],),
    )
    conn.execute(
        "DELETE FROM auth_login_attempt WHERE email_normalizado = %s AND ip_hash = %s",
        (normalized, ip_hash),
    )
    _set_hotel_context(conn, [selected_id])
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_at": expires.isoformat(),
        "user": _user_read(user),
        "selected_hotel": {
            "id_hotel": selected_id,
            "hotel": hotel_names.get(selected_id, "Hotel"),
            "rol": selected_role,
        },
        "memberships": memberships_data,
    }


def authenticate(conn, token: str) -> dict | None:
    token_hash = _token_hash(token)
    row = conn.execute(
        """
        SELECT s.id_sesion, s.id_usuario, s.id_hotel, s.expira_en,
               u.nombre, u.email, u.debe_cambiar_password, u.activo, uh.rol
        FROM sesion_usuario s
        JOIN usuario u ON u.id_usuario = s.id_usuario
        JOIN usuario_hotel uh
          ON uh.id_usuario = s.id_usuario AND uh.id_hotel = s.id_hotel AND uh.activo = true
        WHERE s.token_hash = %s AND s.revocada_en IS NULL AND s.expira_en > now()
        """,
        (token_hash,),
    ).fetchone()
    if row is None or not row["activo"]:
        return None
    _set_hotel_context(conn, [row["id_hotel"]])
    hotel = conn.execute(
        "SELECT nombre FROM hotel WHERE id_hotel = %s",
        (row["id_hotel"],),
    ).fetchone()
    memberships = conn.execute(
        "SELECT id_hotel, rol FROM usuario_hotel WHERE id_usuario = %s AND activo = true ORDER BY id_hotel",
        (row["id_usuario"],),
    ).fetchall()
    all_ids = [item["id_hotel"] for item in memberships]
    _set_hotel_context(conn, all_ids)
    names = conn.execute(
        "SELECT id_hotel, nombre FROM hotel WHERE id_hotel = ANY(%s)",
        (all_ids,),
    ).fetchall()
    names_by_id = {item["id_hotel"]: item["nombre"] for item in names}
    allowed_ids = all_ids if row["rol"] == "ADMIN_CADENA" else [row["id_hotel"]]
    _set_hotel_context(conn, allowed_ids)
    conn.execute(
        "UPDATE sesion_usuario SET ultimo_uso = now() WHERE id_sesion = %s",
        (row["id_sesion"],),
    )
    return {
        "id_sesion": row["id_sesion"],
        "token_hash": token_hash,
        "id_usuario": row["id_usuario"],
        "nombre": row["nombre"],
        "email": row["email"],
        "debe_cambiar_password": row["debe_cambiar_password"],
        "id_hotel": row["id_hotel"],
        "hotel_ids": allowed_ids,
        "hotel": hotel["nombre"] if hotel else "Hotel",
        "rol": row["rol"],
        "memberships": [
            {"id_hotel": item["id_hotel"], "hotel": names_by_id.get(item["id_hotel"], "Hotel"), "rol": item["rol"]}
            for item in memberships
        ],
    }


def logout(conn, auth: dict) -> None:
    conn.execute(
        "UPDATE sesion_usuario SET revocada_en = now() WHERE id_sesion = %s AND revocada_en IS NULL",
        (auth["id_sesion"],),
    )


def switch_hotel(conn, auth: dict, hotel_id: int) -> dict:
    membership = conn.execute(
        """
        SELECT rol FROM usuario_hotel
        WHERE id_usuario = %s AND id_hotel = %s AND activo = true
        """,
        (auth["id_usuario"], hotel_id),
    ).fetchone()
    if membership is None:
        raise AuthError(403, "No tiene acceso al hotel solicitado.")
    _set_hotel_context(conn, [hotel_id])
    hotel = conn.execute(
        "SELECT nombre FROM hotel WHERE id_hotel = %s",
        (hotel_id,),
    ).fetchone()
    conn.execute(
        "UPDATE sesion_usuario SET id_hotel = %s WHERE id_sesion = %s AND revocada_en IS NULL",
        (hotel_id, auth["id_sesion"]),
    )
    _set_hotel_context(conn, [hotel_id])
    return {"id_hotel": hotel_id, "hotel": hotel["nombre"], "rol": membership["rol"]}


def change_password(conn, auth: dict, current_password: str, new_password: str) -> None:
    user = conn.execute(
        "SELECT password_hash FROM usuario WHERE id_usuario = %s FOR UPDATE",
        (auth["id_usuario"],),
    ).fetchone()
    if user is None or not verify_password(current_password, user["password_hash"]):
        raise AuthError(400, "La contraseña actual no es correcta.")
    conn.execute(
        """
        UPDATE usuario SET password_hash = %s, debe_cambiar_password = false
        WHERE id_usuario = %s
        """,
        (hash_password(new_password), auth["id_usuario"]),
    )
    conn.execute(
        """
        UPDATE sesion_usuario SET revocada_en = now()
        WHERE id_usuario = %s AND id_sesion <> %s AND revocada_en IS NULL
        """,
        (auth["id_usuario"], auth["id_sesion"]),
    )
