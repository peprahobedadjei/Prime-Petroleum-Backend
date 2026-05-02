# core/database.py
from supabase import create_client, Client
from core.config import get_settings
from functools import lru_cache

settings = get_settings()


@lru_cache()
def get_db() -> Client:
    return create_client(settings.supabase_url, settings.supabase_key)


@lru_cache()
def get_admin_db() -> Client:
    """Admin client – bypasses row-level security. Use only in backend."""
    return create_client(settings.supabase_url, settings.supabase_service_key)
