from __future__ import annotations

import os
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

if load_dotenv is not None:
    load_dotenv(_ROOT / ".env")


def get_database_url() -> str:
    """Returns the database URL from the environment variables."""
    return os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg2://hw_6_user:hw_6_password@127.0.0.1:5432/hw06",
    )
