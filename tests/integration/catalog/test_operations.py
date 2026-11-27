from types import SimpleNamespace

import pytest

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.operations import list_operations
from backend.bridge.api import DesktopBridge
from backend.infrastructure.persistence.sqlite.database import (
    database_connection,
    initialize_database,
)


@pytest.fixture
def history_db(tmp_path):
    database = tmp_path / "history.sqlite"
    initialize_database(database)
    with database_connection(database) as connection:
        connection.executemany(
            "INSERT INTO operations (repository_name, operation_type, status, "
            "started_at, command, message) VALUES (?, ?, ?, ?, ?, ?)",
            [
                (name, action, status, "2026-11-27T12:00:00Z", "secret", "secret")
                for name, action, status in [
                    ("Alpha", "commit", "succeeded"),
                    ("Beta", "clone", "indeterminate"),
                    ("Alpha", "push", "running"),
                ]
            ],
        )
    return database


def test_history_pagination_and_no_sensitive_fields(history_db):
    first = list_operations(history_db, limit=2)
    assert [row["id"] for row in first["items"]] == [3, 2]
    assert first["next_before"] == 2
    second = list_operations(history_db, before=2, limit=2)
    assert [row["id"] for row in second["items"]] == [1]
    assert second["next_before"] is None
    assert all("command" not in row and "message" not in row for row in first["items"])
    assert first["items"][1]["repository_id"] is None


def test_history_filters(history_db):
    rows = list_operations(history_db, query="ALPHA")["items"]
    assert [row["id"] for row in rows] == [3, 1]
    rows = list_operations(history_db, status="running", query="push")["items"]
    assert rows[0]["id"] == 3
    assert list_operations(history_db, query="%' OR 1=1 --")["items"] == []
    assert list_operations(history_db, status="failed")["items"] == []


def test_history_invalid_arguments(history_db):
    for options in [
        {"status": "unknown"},
        {"query": None},
        {"query": "x" * 201},
        {"before": True},
        {"before": -1},
        {"before": 2**63},
        {"limit": 51},
        {"limit": 0},
        {"limit": True},
    ]:
        with pytest.raises(CatalogError):
            list_operations(history_db, **options)


def test_history_bridge(monkeypatch, history_db):
    monkeypatch.setattr(
        "backend.bridge.api.get_application_paths",
        lambda: SimpleNamespace(database=history_db),
    )
    bridge = DesktopBridge()
    assert bridge.get_operations(limit=1)["data"]["items"][0]["id"] == 3
    assert not bridge.get_operations(status="unknown")["ok"]
