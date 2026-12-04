from functools import lru_cache
from typing import Literal
from pydantic import PostgresDsn
from pydantic_settings import SettingsConfigDict, BaseSettings


class Settings(BaseSettings):
    app_name: str = "Library Catalog API"
    docs_url: str = "/docs"
    redoc_url: str = "/redoc"
    environment: Literal["development", "staging", "production"]
    debug: bool = False
    database_url: PostgresDsn
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    api_v1_prefix: str = "/api/v1"
    database_pool_size: int = 20
    openlibrary_base_url: str = "https://openlibrary.org"
    openlibrary_timeout: float = 10.0
    cors_origins: list[str] = ['*']

    model_config = SettingsConfigDict(env_file=".env")


@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
