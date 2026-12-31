"""Create the first local HotelManager account without publishing credentials."""

from __future__ import annotations

import getpass
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

import psycopg  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.modules.auth.service import hash_password  # noqa: E402


ROLES = {
    "1": "ADMIN_CADENA",
    "2": "ADMIN_HOTEL",
    "3": "RECEPCION",
    "4": "FINANZAS",
    "5": "MANTENIMIENTO",
}


def main() -> None:
    print("Alta local de usuario HotelManager")
    name = input("Nombre completo: ").strip()
    email = input("Correo: ").strip().lower()
    if not name or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise SystemExit("Nombre o correo inválido.")
    print("Roles: 1 Administrador de cadena | 2 Administrador de hotel | 3 Recepción | 4 Finanzas | 5 Mantenimiento")
    role = ROLES.get(input("Rol (1-5): ").strip())
    if role is None:
        raise SystemExit("Rol no válido.")
    password = getpass.getpass("Contraseña temporal (mínimo 12 caracteres): ")
    confirm = getpass.getpass("Repetir contraseña: ")
    if len(password) < 12 or password != confirm:
        raise SystemExit("La contraseña no coincide o no alcanza 12 caracteres.")

    with psycopg.connect(settings.database_url) as conn:
        if conn.execute("SELECT 1 FROM usuario WHERE lower(email) = %s", (email,)).fetchone():
            raise SystemExit("Ya existe una cuenta con ese correo.")
        hotels = conn.execute("SELECT id_hotel, nombre FROM hotel ORDER BY id_hotel").fetchall()
        if not hotels:
            raise SystemExit("No hay hoteles cargados. Restaure el esquema y el seed primero.")
        if role == "ADMIN_CADENA":
            selected = hotels
        else:
            print("Hoteles disponibles:")
            for hotel in hotels:
                print(f"  {hotel['id_hotel']}: {hotel['nombre']}")
            try:
                hotel_id = int(input("ID del hotel: ").strip())
            except ValueError as exc:
                raise SystemExit("ID de hotel inválido.") from exc
            selected = [hotel for hotel in hotels if hotel["id_hotel"] == hotel_id]
            if not selected:
                raise SystemExit("El hotel seleccionado no existe.")

        user = conn.execute(
            """
            INSERT INTO usuario (nombre, email, password_hash, activo, debe_cambiar_password)
            VALUES (%s, %s, %s, true, true)
            RETURNING id_usuario
            """,
            (name, email, hash_password(password)),
        ).fetchone()
        for hotel in selected:
            conn.execute(
                """
                INSERT INTO usuario_hotel (id_usuario, id_hotel, rol, activo)
                VALUES (%s, %s, %s, true)
                """,
                (user["id_usuario"], hotel["id_hotel"], role),
            )

    print(f"Usuario creado. ID interno: {user['id_usuario']}")
    print("Debe iniciar sesión y cambiar la contraseña temporal antes de operar.")


if __name__ == "__main__":
    main()
