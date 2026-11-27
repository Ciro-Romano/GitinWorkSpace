"""Allowlisted, local user interface preferences. No Git operations."""

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from backend.infrastructure.persistence.sqlite.database import database_connection

DEFAULTS = {
    "theme": "system",
    "sidebar_compact": False,
    "density": "normal",
    "operations_panel_open": False,
    "editor": "vscode",
}
LAST_REPOSITORY_KEY = "workspace.last_repository_by_id"


class PreferenceError(ValueError):
    """Invalid or stale preference request."""


def _valid(key: str, value: object) -> bool:
    if key == "theme":
        return isinstance(value, str) and value in ("dark", "light", "system")
    if key == "editor":
        return isinstance(value, str) and value in (
            "vscode",
            "vscode_insiders",
            "vscodium",
        )
    if key == "density":
        return isinstance(value, str) and value in ("normal", "compact")
    return key in ("sidebar_compact", "operations_panel_open") and type(value) is bool


def _read(connection: sqlite3.Connection, key: str, default: object) -> object:
    row = connection.execute(
        "SELECT value FROM preferences WHERE key=?", (key,)
    ).fetchone()
    return json.loads(row[0]) if row else default


def _write(connection: sqlite3.Connection, key: str, value: object) -> None:
    connection.execute(
        "INSERT INTO preferences(key,value,updated_at) VALUES (?,?,?) "
        "ON CONFLICT(key) DO UPDATE SET value=excluded.value, "
        "updated_at=excluded.updated_at",
        (key, json.dumps(value), datetime.now(UTC).isoformat()),
    )


def get_preferences(database: Path) -> dict:
    with database_connection(database) as connection:
        connection.execute("BEGIN")
        result = {}
        for key, default in DEFAULTS.items():
            value = _read(connection, f"interface.{key}", default)
            result[key] = value if _valid(key, value) else default
        return result


def save_preference(database: Path, key: str, value: object) -> None:
    if not isinstance(key, str) or not _valid(key, value):
        raise PreferenceError("Preferencia no válida.")
    with database_connection(database) as connection:
        _write(connection, f"interface.{key}", value)


def _selections(connection: sqlite3.Connection) -> dict:
    value = _read(connection, LAST_REPOSITORY_KEY, {})
    return value if isinstance(value, dict) else {}


def last_repository(connection: sqlite3.Connection, workspace_id: int) -> int | None:
    rid = _selections(connection).get(str(workspace_id))
    if (
        type(rid) is not int
        or not connection.execute(
            "SELECT 1 FROM workspace_repositories "
            "WHERE workspace_id=? AND repository_id=?",
            (workspace_id, rid),
        ).fetchone()
    ):
        return None
    return rid


def forget_repository(
    connection: sqlite3.Connection, workspace_id: int, repository_id: int | None = None
) -> None:
    selections = _selections(connection)
    key = str(workspace_id)
    if key in selections and (
        repository_id is None or selections[key] == repository_id
    ):
        del selections[key]
        _write(connection, LAST_REPOSITORY_KEY, selections)


def save_last_repository(database: Path, workspace_id: int, repository_id: int) -> None:
    if type(workspace_id) is not int or type(repository_id) is not int:
        raise PreferenceError("Identificador inválido.")
    with database_connection(database) as connection:
        connection.execute("BEGIN IMMEDIATE")
        try:
            if not connection.execute(
                "SELECT 1 FROM workspace_repositories "
                "WHERE workspace_id=? AND repository_id=?",
                (workspace_id, repository_id),
            ).fetchone():
                raise PreferenceError("El repositorio no pertenece al espacio.")
            selections = _selections(connection)
            selections[str(workspace_id)] = repository_id
            _write(connection, LAST_REPOSITORY_KEY, selections)
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
