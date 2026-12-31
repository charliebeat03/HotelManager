"""Fail CI when the documented initial API route inventory drifts from OpenAPI."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.main import app  # noqa: E402

EXPECTED = {
    ("GET", "/api/v1/health"),
    ("GET", "/api/v1/hotels"),
    ("GET", "/api/v1/hotels/{hotel_id}"),
    ("GET", "/api/v1/hotels/{hotel_id}/rooms"),
    ("GET", "/api/v1/hotels/{hotel_id}/currencies"),
    ("GET", "/api/v1/hotels/{hotel_id}/room-rates"),
    ("POST", "/api/v1/hotels/{hotel_id}/room-rates"),
    ("GET", "/api/v1/reservations"),
    ("GET", "/api/v1/reservations/{reservation_id}"),
    ("POST", "/api/v1/reservations"),
    ("GET", "/api/v1/clients"),
    ("GET", "/api/v1/clients/{id_cliente}"),
    ("POST", "/api/v1/clients"),
}


def main() -> None:
    document = app.openapi()
    actual = {
        (method.upper(), path)
        for path, operations in document["paths"].items()
        for method in operations
        if path != "/" and method.lower() in {"get", "post", "put", "patch", "delete"}
    }
    missing = sorted(EXPECTED - actual)
    undocumented = sorted(actual - EXPECTED)
    if missing or undocumented:
        print(f"Missing from OpenAPI: {missing}")
        print(f"New/changed routes to document: {undocumented}")
        raise SystemExit(1)
    print(f"OK: OpenAPI matches the {len(EXPECTED)} documented HTTP operations.")


if __name__ == "__main__":
    main()
