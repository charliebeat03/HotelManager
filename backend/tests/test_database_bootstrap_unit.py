from unittest.mock import MagicMock

import pytest

from app.core import database_bootstrap as bootstrap


def test_database_name_is_read_from_conninfo(monkeypatch):
    monkeypatch.setattr(
        bootstrap.settings,
        "database_url",
        "postgresql://user:secret@localhost:5432/hotelmanager_local",
    )
    monkeypatch.setattr(bootstrap.settings, "database_admin_db", "postgres")
    assert bootstrap._database_name() == "hotelmanager_local"


def test_database_name_cannot_be_the_maintenance_database(monkeypatch):
    monkeypatch.setattr(
        bootstrap.settings,
        "database_url",
        "postgresql://user:secret@localhost:5432/postgres",
    )
    monkeypatch.setattr(bootstrap.settings, "database_admin_db", "postgres")
    with pytest.raises(RuntimeError, match="base administrativa"):
        bootstrap._database_name()


def test_existing_database_is_never_reinitialized(monkeypatch):
    admin = MagicMock()
    admin.execute.return_value.fetchone.return_value = (1,)
    connection = MagicMock()
    connection.__enter__.return_value = admin
    connection.__exit__.return_value = False

    monkeypatch.setattr(bootstrap.settings, "auto_create_database", True)
    monkeypatch.setattr(
        bootstrap.settings,
        "database_url",
        "postgresql://user:secret@localhost:5432/hotelmanager_local",
    )
    monkeypatch.setattr(bootstrap.settings, "database_admin_db", "postgres")
    monkeypatch.setattr(bootstrap.psycopg, "connect", MagicMock(return_value=connection))
    initialize = MagicMock()
    monkeypatch.setattr(bootstrap, "_initialize_new_database", initialize)

    assert bootstrap.ensure_database_exists() is False
    initialize.assert_not_called()
