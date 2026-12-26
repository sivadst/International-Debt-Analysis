"""Load only the project configuration. Never log connection options."""

import os
import re
from contextlib import closing

import mysql.connector
import pandas as pd
from dotenv import load_dotenv

from src.data_cleaning import ROOT

load_dotenv(ROOT / ".env")


def database():
    name = os.getenv("DB_NAME", "ids_capstone")
    if not re.fullmatch("ids_[a-zA-Z0-9_]{1,50}", name):
        raise ValueError("Use a dedicated database with an ids_ prefix")
    return name


def mysql_configured():
    """Ignore partial or unrelated database settings inherited from older deployments."""
    if not all(os.getenv(key) for key in ("DB_NAME", "DB_USER", "DB_PASSWORD")):
        return False
    try:
        database()
        return 1 <= int(os.getenv("DB_PORT", "3306")) <= 65535
    except ValueError:
        return False


def connect(server=False):
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=None if server else database(),
        charset="utf8mb4",
        connection_timeout=5,
    )


def query(sql, params=()):
    with closing(connect()) as db, db.cursor() as cur:
        cur.execute(sql, params)
        return pd.DataFrame(cur.fetchall(), columns=cur.column_names)
