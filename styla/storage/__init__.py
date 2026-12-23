"""Storage backends for STYLA.

SQLite is the zero-config default; Supabase is used automatically when
``SUPABASE_URL`` and ``SUPABASE_KEY`` are set.
"""

from styla.config import get_env
from styla.storage.base import Storage
from styla.storage.sqlite import SQLiteStorage


def build_storage() -> Storage:
    """Pick a backend from the environment.

    ``STORAGE_BACKEND`` can force ``sqlite`` or ``supabase``; the default
    ``auto`` uses Supabase when its credentials are configured, SQLite
    otherwise.
    """
    backend = (get_env("STORAGE_BACKEND") or "auto").lower()
    supabase_url = get_env("SUPABASE_URL")
    supabase_key = get_env("SUPABASE_KEY")
    if backend == "supabase" or (backend == "auto" and supabase_url and supabase_key):
        if not (supabase_url and supabase_key):
            raise RuntimeError(
                "STORAGE_BACKEND=supabase requires SUPABASE_URL and SUPABASE_KEY"
            )
        from styla.storage.supabase import SupabaseStorage

        return SupabaseStorage(supabase_url, supabase_key)
    return SQLiteStorage(get_env("STYLA_DB_PATH", "styla.db"))
