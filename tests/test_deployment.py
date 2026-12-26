"""A legacy database setting must not break the public Community Cloud app."""

from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from src.data_cleaning import ROOT
from src.database_connection import mysql_configured


@pytest.mark.parametrize(
    "name,port,expected",
    [
        ("legacy_debt", "3306", False),
        ("", "3306", False),
        ("ids_capstone", "invalid", False),
        ("ids_capstone", "65536", False),
        ("ids_capstone", "3306", True),
    ],
)
def test_mysql_configuration(monkeypatch, name, port, expected):
    monkeypatch.setenv("DB_USER", "test_reader")
    monkeypatch.setenv("DB_PASSWORD", "test_only")
    monkeypatch.setenv("DB_NAME", name)
    monkeypatch.setenv("DB_PORT", port)
    assert mysql_configured() is expected
    monkeypatch.delenv("DB_PASSWORD")
    assert not mysql_configured()


def test_legacy_cloud_settings_use_snapshot(monkeypatch):
    monkeypatch.setenv("DB_USER", "test_reader")
    monkeypatch.setenv("DB_PASSWORD", "test_only")
    monkeypatch.setenv("DB_NAME", "legacy_debt")
    with patch(
        "src.database_connection.connect",
        side_effect=AssertionError("Unexpected database access"),
    ):
        app = AppTest.from_file(
            str(ROOT / "dashboard/app.py"), default_timeout=45
        ).run()
        assert not app.exception and not app.error
        assert app.selectbox(key="source").options == ["Local dataset"]
        assert app.metric[0].value == "$8.94tn"
        assert app.metric[2].value == "120 / 120"
