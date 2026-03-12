from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Sistema de Certificado de Domicilio"
    app_env: str = Field(default="development", validation_alias="APP_ENV")
    secret_key: str = Field(default="change-me", validation_alias="APP_SECRET_KEY")
    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@127.0.0.1:5432/certificado_domicilio",
        validation_alias="DATABASE_URL",
    )
    storage_root: Path = Field(default=Path("./storage"), validation_alias="APP_STORAGE_ROOT")
    session_cookie_name: str = Field(default="certdom_session", validation_alias="APP_SESSION_COOKIE_NAME")
    session_ttl_hours: int = Field(default=168, validation_alias="APP_SESSION_TTL_HOURS")
    cors_origins: list[str] = Field(default_factory=lambda: ["http://127.0.0.1:3000"], validation_alias="APP_CORS_ORIGINS")
    session_cookie_secure: bool = False

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, list):
            return value
        return [item.strip() for item in value.split(",") if item.strip()]

    @field_validator("storage_root", mode="before")
    @classmethod
    def normalize_storage_root(cls, value: str | Path) -> Path:
        return Path(value).expanduser().resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()
