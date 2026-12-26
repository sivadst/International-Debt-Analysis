"""Choose the dashboard source without opening an unrelated database."""

import os

from src.database_connection import database


def mysql_configured():
    """Ignore partial or unrelated database settings inherited from older deployments."""
    if not all(os.getenv(key) for key in ("DB_NAME", "DB_USER", "DB_PASSWORD")):
        return False
    try:
        database()
        return 1 <= int(os.getenv("DB_PORT", "3306")) <= 65535
    except ValueError:
        return False
