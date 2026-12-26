import secrets
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    database_url: str = "sqlite:///./intellidocs.db"
    secret_key: str = Field(default_factory=lambda: secrets.token_urlsafe(32), min_length=32)
    access_token_expire_minutes: int = Field(default=60, gt=0)
    chroma_persist_directory: str = "./storage/chroma"
    upload_directory: str = "./storage/uploads"
    max_upload_size_mb: int = Field(default=20, gt=0)
    frontend_url: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    Path(settings.upload_directory).mkdir(parents=True, exist_ok=True)
    Path(settings.chroma_persist_directory).mkdir(parents=True, exist_ok=True)
    return settings
