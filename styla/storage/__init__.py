"""Storage backends for STYLA.

SQLite is the zero-config default; Supabase is used automatically when
``SUPABASE_URL`` and ``SUPABASE_KEY`` are set.
"""

from styla.config import get_env
from styla.storage.base import Storage
from styla.storage.sqlite import SQLiteStorage


def build_storage() -> Storage:
    supabase_url = get_env("SUPABASE_URL")
    supabase_key = get_env("SUPABASE_KEY")
    if supabase_url and supabase_key:
        from styla.storage.supabase import SupabaseStorage

        return SupabaseStorage(supabase_url, supabase_key)
    return SQLiteStorage(get_env("STYLA_DB_PATH", "styla.db"))
