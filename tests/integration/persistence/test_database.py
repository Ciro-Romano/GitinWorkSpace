"""Persistence tests using isolated temporary databases."""

import json
import sqlite3

import pytest

from backend.infrastructure.persistence.migrations import v001
from backend.infrastructure.persistence.sqlite.database import (
    EXPECTED_TABLES,
    SchemaError,
    database_connection,
    initialize_database,
)

NOW = "2026-11-26T00:00:00+00:00"


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "data" / "test.sqlite"
    initialize_database(path)
    return path


def insert_repository(connection):
    return connection.execute(
        "INSERT INTO repositories (name, path, normalized_path, created_at, "
        "updated_at) VALUES (?, ?, ?, ?, ?)",
        ("Test", "C:/test", "c:/test", NOW, NOW),
    ).lastrowid


def test_schema(db):
    with database_connection(db) as conn:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_schema WHERE type = 'table'"
            )
        }
        assert tables == EXPECTED_TABLES
        assert conn.execute("PRAGMA user_version").fetchone()[0] == 1
        assert conn.execute("SELECT version FROM schema_migrations").fetchone()[0] == 1


def test_connection_settings(db):
    with database_connection(db) as conn:
        assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
        assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert conn.execute("PRAGMA busy_timeout").fetchone()[0] == 5000


def test_seed_defaults(db):
    with database_connection(db) as conn:
        workspace = conn.execute("SELECT id, name FROM workspaces").fetchone()
        assert workspace[1] == "General"
        values = {
            row[0]: json.loads(row[1])
            for row in conn.execute("SELECT key, value FROM preferences")
        }
        assert values == {
            **v001.DEFAULT_PREFERENCES,
            "workspace.active_id": workspace[0],
        }


def test_reopen_preserves_data(db):
    with database_connection(db) as conn:
        conn.execute(
            "UPDATE preferences SET value = ? WHERE key = ?",
            ('"dark"', "interface.theme"),
        )
    initialize_database(db)
    with database_connection(db) as conn:
        assert conn.execute("SELECT count(*) FROM workspaces").fetchone()[0] == 1
        assert conn.execute("SELECT count(*) FROM schema_migrations").fetchone()[0] == 1
        assert (
            conn.execute(
                "SELECT value FROM preferences WHERE key = 'interface.theme'"
            ).fetchone()[0]
            == '"dark"'
        )


def test_repository_pending_and_unique(db):
    with database_connection(db) as conn:
        rid = insert_repository(conn)
        assert (
            conn.execute(
                "SELECT trust_status FROM repositories WHERE id = ?", (rid,)
            ).fetchone()[0]
            == "pending"
        )
        with pytest.raises(sqlite3.IntegrityError):
            insert_repository(conn)


@pytest.mark.parametrize("status", ["invalid", "trusted"])
def test_invalid_trust(db, status):
    with database_connection(db) as conn:
        rid = insert_repository(conn)
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "UPDATE repositories SET trust_status = ? WHERE id = ?", (status, rid)
            )


def test_trust_with_identity(db):
    with database_connection(db) as conn:
        rid = insert_repository(conn)
        conn.execute(
            "UPDATE repositories SET trust_status = 'trusted', "
            "trust_identity = ?, trust_decided_at = ? WHERE id = ?",
            ("test-identity", NOW, rid),
        )
        assert (
            conn.execute("SELECT trust_status FROM repositories").fetchone()[0]
            == "trusted"
        )


def test_foreign_keys(db):
    with database_connection(db) as conn:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO repository_metadata (repository_id) VALUES (999)")


def test_delete_catalog_preserves_history(db):
    with database_connection(db) as conn:
        rid = insert_repository(conn)
        wid = conn.execute("SELECT id FROM workspaces").fetchone()[0]
        conn.execute(
            "INSERT INTO workspace_repositories "
            "(workspace_id, repository_id, sort_order, created_at) VALUES (?, ?, 0, ?)",
            (wid, rid, NOW),
        )
        conn.execute(
            "INSERT INTO repository_metadata (repository_id) VALUES (?)", (rid,)
        )
        conn.execute(
            "INSERT INTO operations "
            "(repository_id, repository_name, operation_type, status, started_at) "
            "VALUES (?, 'Test', 'status', 'succeeded', ?)",
            (rid, NOW),
        )
        conn.execute("DELETE FROM repositories WHERE id = ?", (rid,))
        assert (
            conn.execute("SELECT count(*) FROM workspace_repositories").fetchone()[0]
            == 0
        )
        assert (
            conn.execute("SELECT count(*) FROM repository_metadata").fetchone()[0] == 0
        )
        assert tuple(
            conn.execute(
                "SELECT repository_id, repository_name FROM operations"
            ).fetchone()
        ) == (None, "Test")


def test_invalid_json(db):
    with database_connection(db) as conn:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "UPDATE preferences SET value = 'invalid' WHERE key = 'interface.theme'"
            )


def test_future_schema_rejected(db):
    with database_connection(db) as conn:
        conn.execute("PRAGMA user_version = 2")
    with pytest.raises(SchemaError):
        initialize_database(db)
    with database_connection(db) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == 2


def test_unknown_database_rejected(tmp_path):
    path = tmp_path / "unknown.sqlite"
    with database_connection(path) as conn:
        conn.execute("CREATE TABLE unrelated (id INTEGER)")
    with pytest.raises(SchemaError):
        initialize_database(path)


def test_migration_rollback(tmp_path, monkeypatch):
    path = tmp_path / "broken.sqlite"

    def fail(connection, now):
        connection.execute("CREATE TABLE partial (id INTEGER)")
        raise RuntimeError("Simulated failure")

    monkeypatch.setattr(v001, "apply", fail)
    with pytest.raises(RuntimeError, match="Simulated failure"):
        initialize_database(path)
    with database_connection(path) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == 0
        assert (
            conn.execute(
                "SELECT count(*) FROM sqlite_schema WHERE type = 'table'"
            ).fetchone()[0]
            == 0
        )
