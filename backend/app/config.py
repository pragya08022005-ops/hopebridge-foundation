"""Settings come from environment variables (or .env), never from source code."""
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    secret_key: str = Field(min_length=32)  # signs login tokens; app won't start without it
    access_token_minutes: int = 30
    allowed_origins: str = "http://localhost:5500"

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache  # read the environment once
def get_settings() -> Settings:
    return Settings()
