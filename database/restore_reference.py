from __future__ import annotations

import argparse
import base64
import io
import hashlib
import tarfile
from pathlib import Path

EXPECTED = {
    "hotelmanager.sql",
    "datos_prueba.sql",
    "consultas_prueba.sql",
    "pruebas_restricciones.sql",
    "README.md",
    "Checklist_Validacion.md",
}

EXPECTED_SHA256 = {
    "hotelmanager.sql": "1c45e4aed93ce36b9452ebb3ee4ce73a0589522811e1cf517be7d111c5876aea",
    "datos_prueba.sql": "2d548eea3868da70ba8cd3403293799e1e143b2a0017158966081cac99957283",
    "consultas_prueba.sql": "1d72da26b02bc8fb989bcbcce23ae629e543b689ac491d9a92b0cf7afabee7cc",
    "pruebas_restricciones.sql": "2d97b98fce8f45623ffd328dcaab18db131e793be18f19d0095cabf7e10903c0",
    "README.md": "5a6244dfc500afe98ca74204c2d7f351f045b0f992eefa88e869579da6ff8f5c",
    "Checklist_Validacion.md": "67a72bd685942b759785668e766b9c72be2b2ac13f98474e3c1a37d7aac0a28d",
}


def restore(archive_b64: Path, output_dir: Path) -> list[Path]:
    payload = base64.b64decode(archive_b64.read_text(encoding="ascii"), validate=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    restored: list[Path] = []
    with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
        members = archive.getmembers()
        names = {Path(member.name).name for member in members}
        if names != EXPECTED or any(member.isdir() or not member.isfile() for member in members):
            raise ValueError("El paquete no coincide con la lista cerrada de archivos esperados")
        for member in members:
            name = Path(member.name).name
            target = (output_dir / name).resolve()
            if target.parent != output_dir.resolve():
                raise ValueError("Ruta de extracción no permitida")
            source = archive.extractfile(member)
            if source is None:
                raise ValueError(f"No se pudo leer {name}")
            data = source.read()
            digest = hashlib.sha256(data).hexdigest()
            if digest != EXPECTED_SHA256[name]:
                raise ValueError(f"SHA-256 no coincide para {name}: {digest}")
            target.write_bytes(data)
            restored.append(target)
    return restored


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Restaura los SQL originales de HotelManager.")
    parser.add_argument("--output-dir", type=Path, default=project_root / "database/source/restored")
    parser.add_argument("--archive", type=Path, default=project_root / "database/source/design-sql.tar.gz.b64")
    args = parser.parse_args()
    for path in restore(args.archive, args.output_dir):
        print(path)
