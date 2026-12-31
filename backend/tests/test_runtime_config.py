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
