from __future__ import annotations

import argparse
import base64
import io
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
            target.write_bytes(source.read())
            restored.append(target)
    return restored


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Restaura los SQL originales de HotelManager.")
    parser.add_argument("--output-dir", type=Path, default=Path("database/source/restored"))
    parser.add_argument("--archive", type=Path, default=Path("database/source/design-sql.tar.gz.b64"))
    args = parser.parse_args()
    for path in restore(args.archive, args.output_dir):
        print(path)
