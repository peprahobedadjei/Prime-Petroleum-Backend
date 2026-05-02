# core/config.py
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    app_name: str = "Prime Petroleum"
    app_env: str = "development"

    supabase_url: str
    supabase_key: str
    supabase_service_key: str

    groq_api_key: str
    youtube_api_key: str = ""   # optional now

    jwt_secret: str
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 7

    cors_origins: str = "*"

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()