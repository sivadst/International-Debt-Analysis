
import os
from pathlib import Path

import certifi
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load the root project .env file for local development
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def get_setting(key, default=None):
    """
    Read Streamlit Cloud secrets first.
    Fall back to local environment variables.
    """
    try:
        import streamlit as st

        value = st.secrets.get(key)

        if value is not None and str(value).strip():
            return str(value)

    except Exception:
        pass

    return os.getenv(key, default)


def get_database_connection(use_db=True):
    """
    Connect to remote MySQL-compatible TiDB Cloud.

    use_db=False is used when creating the database
    and its initial schema.
    """
    host = get_setting("DB_HOST")
    user = get_setting("DB_USER")
    password = get_setting("DB_PASSWORD")
    port = int(get_setting("DB_PORT", "4000"))

    database = get_setting(
        "DB_NAME",
        "international_debt_db"
    )

    if not host or not user or not password:
        print("Database credentials are missing.")
        return None

    config = {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "connection_timeout": 15,

        # Secure TiDB Cloud connection
        "ssl_verify_cert": True,
        "ssl_verify_identity": True,
        "ssl_ca": certifi.where(),

        "use_pure": True
    }

    if use_db:
        config["database"] = database

    try:
        connection = mysql.connector.connect(**config)

        if connection.is_connected():
            return connection

    except Error as e:
        print(f"MySQL connection error: {e}")

    return None


def close_connection(connection):
    if connection and connection.is_connected():
        connection.close()


if __name__ == "__main__":
    conn = get_database_connection(use_db=False)

    if conn:
        print("Successfully connected to remote database!")
        close_connection(conn)
    else:
        print("Database connection failed.")
