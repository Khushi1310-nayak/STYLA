"""Environment configuration.

Loads KEY=VALUE pairs from a local ``.env`` file without pulling in
python-dotenv. Existing environment variables always win, so deployment
platforms can inject secrets normally.
"""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_env(path: str | Path | None = None) -> None:
    """Load a .env file into os.environ (no-op when the file doesn't exist)."""
    env_path = Path(path) if path else PROJECT_ROOT / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def get_env(name: str, default: str | None = None) -> str | None:
    """Return a non-empty environment value or the default."""
    value = os.environ.get(name)
    return value if value else default
