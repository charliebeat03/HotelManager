from typing import Literal

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "HotelManager API"
    app_env: Literal["development", "local", "test", "production"] = "development"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "postgresql://postgres:postgres@127.0.0.1:5432/hotelmanager"
    database_admin_db: str = "postgres"
    auto_create_database: bool = True
    db_pool_min_size: int = 1
    db_pool_max_size: int = 10
    db_pool_timeout_seconds: float = 10.0
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @field_validator("api_v1_prefix")
    @classmethod
    def validate_api_prefix(cls, value: str) -> str:
        value = value.strip()
        if not value.startswith("/") or value == "/":
            raise ValueError("API_V1_PREFIX debe ser una ruta absoluta no vacía")
        return value.rstrip("/")

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: str) -> str:
        value = value.strip()
        if not value.startswith(("postgresql://", "postgres://")):
            raise ValueError("DATABASE_URL debe ser una URL PostgreSQL válida")
        return value

    @field_validator("database_admin_db")
    @classmethod
    def validate_admin_database(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("DATABASE_ADMIN_DB no puede estar vacío")
        return value

    @field_validator("cors_origins")
    @classmethod
    def validate_cors_origins(cls, value: str) -> str:
        origins = [origin.strip() for origin in value.split(",") if origin.strip()]
        if not origins:
            raise ValueError("Debe configurarse al menos un origen CORS explícito")
        if "*" in origins:
            raise ValueError("No se permite CORS wildcard en HotelManager")
        return ",".join(origins)

    @model_validator(mode="after")
    def validate_runtime_settings(self):
        if self.db_pool_min_size < 0:
            raise ValueError("DB_POOL_MIN_SIZE no puede ser negativo")
        if self.db_pool_max_size < 1 or self.db_pool_max_size < self.db_pool_min_size:
            raise ValueError("DB_POOL_MAX_SIZE debe ser mayor o igual al mínimo y al menos 1")
        if self.db_pool_timeout_seconds <= 0:
            raise ValueError("DB_POOL_TIMEOUT_SECONDS debe ser mayor que cero")
        if self.app_env == "production":
            if self.auto_create_database:
                raise ValueError("AUTO_CREATE_DATABASE debe ser false en producción")
            if self.database_url == "postgresql://postgres:postgres@127.0.0.1:5432/hotelmanager":
                raise ValueError("DATABASE_URL debe configurarse explícitamente en producción; no se permite el valor local predeterminado")
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
