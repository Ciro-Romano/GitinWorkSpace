"""SQLite connections and transactional initialization for schema version 1."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from backend.infrastructure.persistence.migrations import v001

SCHEMA_VERSION = v001.VERSION
EXPECTED_TABLES = frozenset(
    {
        "workspaces",
        "repositories",
        "workspace_repositories",
        "operations",
        "repository_metadata",
        "preferences",
        "schema_migrations",
    }
)


class SchemaError(RuntimeError):
    """The database cannot be opened safely by this version."""


@contextmanager
def database_connection(path: Path) -> Iterator[sqlite3.Connection]:
    """Open a connection with foreign keys and explicit transaction control."""
    connection = sqlite3.connect(path, timeout=5.0, isolation_level=None)
    try:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 5000")
        yield connection
    finally:
        connection.close()


def _user_tables(connection: sqlite3.Connection) -> set[str]:
    return {
        row[0]
        for row in connection.execute(
            "SELECT name FROM sqlite_schema WHERE type = 'table' "
            "AND name NOT LIKE 'sqlite_%'"
        )
    }


def _verify_integrity(connection: sqlite3.Connection) -> None:
    if [row[0] for row in connection.execute("PRAGMA quick_check")] != ["ok"]:
        raise SchemaError("SQLite integrity check failed.")
    if connection.execute("PRAGMA foreign_key_check").fetchone() is not None:
        raise SchemaError("SQLite foreign key check failed.")


def _validate_version(connection: sqlite3.Connection) -> int:
    version = int(connection.execute("PRAGMA user_version").fetchone()[0])
    tables = _user_tables(connection)
    if version == 0 and not tables:
        return version
    if version != SCHEMA_VERSION:
        raise SchemaError(f"Unsupported database schema version: {version}.")
    if tables != EXPECTED_TABLES:
        raise SchemaError("Database tables do not match the expected schema.")
    versions = [
        row[0]
        for row in connection.execute(
            "SELECT version FROM schema_migrations ORDER BY version"
        )
    ]
    if versions != [SCHEMA_VERSION]:
        raise SchemaError("Migration history does not match the schema version.")
    return version


def initialize_database(path: Path) -> None:
    """Initialize a new database or verify an existing version-1 database."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with database_connection(path) as connection:
        _validate_version(connection)
        mode = connection.execute("PRAGMA journal_mode = WAL").fetchone()[0]
        if mode.lower() != "wal":
            raise SchemaError("Could not enable SQLite WAL mode.")
        connection.execute("BEGIN IMMEDIATE")
        try:
            version = _validate_version(connection)
            if version == 0:
                now = datetime.now(UTC).isoformat()
                v001.apply(connection, now)
                connection.execute(
                    "INSERT INTO schema_migrations VALUES (?, ?, ?)",
                    (v001.VERSION, v001.DESCRIPTION, now),
                )
                connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
            _validate_version(connection)
            _verify_integrity(connection)
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
