import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_config_parses_explicit_cors_origins():
    config = Settings(
        _env_file=None,
        cors_origins="http://localhost:5173, http://127.0.0.1:5173",
    )
    assert config.cors_origin_list == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


def test_config_rejects_wildcard_cors():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, cors_origins="*")


def test_config_rejects_auto_database_creation_in_production():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, app_env="production", auto_create_database=True)


def test_config_rejects_invalid_pool_bounds():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, db_pool_min_size=5, db_pool_max_size=2)


def test_config_rejects_non_positive_pool_timeout():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, db_pool_timeout_seconds=0)


def test_cors_preflight_allows_only_configured_frontend_origin(api_client):
    allowed = api_client.options(
        "/api/v1/health",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert allowed.status_code == 200
    assert allowed.headers.get("access-control-allow-origin") == "http://localhost:5173"

    denied = api_client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert "access-control-allow-origin" not in denied.headers


def test_production_requires_explicit_database_url(monkeypatch):
    with pytest.raises(ValidationError, match="DATABASE_URL"):
        Settings(
            _env_file=None,
            app_env="production",
            auto_create_database=False,
            database_url="postgresql://postgres:postgres@127.0.0.1:5432/hotelmanager",
        )


def test_validation_errors_use_standard_safe_envelope(api_client):
    response = api_client.get("/api/v1/hotels/1/rooms?limit=201")
    assert response.status_code == 422
    payload = response.json()
    assert payload["detail"] == "Los datos enviados no son válidos."
    assert payload["error"]["code"] == "VALIDATION_ERROR"
    assert payload["error"]["fields"]
    assert all("input" not in field for field in payload["error"]["fields"])


def test_http_errors_use_standard_envelope(api_client):
    response = api_client.get("/api/v1/hotels/2147483647/rooms")
    assert response.status_code == 404
    payload = response.json()
    assert payload["error"]["code"] == "HTTP_ERROR"
    assert payload["detail"] == "Hotel no encontrado"
