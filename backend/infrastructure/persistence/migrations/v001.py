"""Initial application schema (DAT-001 through DAT-007)."""

import json
import sqlite3

VERSION = 1
DESCRIPTION = "Initial application schema"
DEFAULT_PREFERENCES = {
    "interface.theme": "system",
    "interface.language": "es",
    "interface.sidebar_compact": False,
    "interface.density": "normal",
    "workspace.active_id": None,
    "repository.default_path": None,
    "git.executable_path": None,
    "editor.executable_path": None,
    "dashboard.refresh_interval": 0,
    "operations.retention_days": 90,
    "interface.window_bounds": None,
    "interface.scale": 1.0,
    "interface.panel_sizes": {},
    "interface.operations_panel_open": False,
    "interface.repository_view": "list",
    "workspace.last_repository_by_id": {},
    "terminal.executable_path": None,
}

STATEMENTS = (
    """CREATE TABLE schema_migrations (
        version INTEGER PRIMARY KEY CHECK (version > 0),
        description TEXT NOT NULL,
        applied_at TEXT NOT NULL
    )""",
    """CREATE TABLE workspaces (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL CHECK (length(trim(name)) > 0),
        normalized_name TEXT NOT NULL UNIQUE
            CHECK (length(normalized_name) > 0),
        description TEXT,
        color TEXT,
        icon TEXT,
        sort_order INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )""",
    """CREATE TABLE repositories (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        path TEXT NOT NULL,
        normalized_path TEXT NOT NULL UNIQUE,
        description TEXT,
        worktree_identity TEXT UNIQUE,
        common_dir_identity TEXT,
        trust_status TEXT NOT NULL DEFAULT 'pending'
            CHECK (trust_status IN ('pending', 'trusted', 'restricted')),
        trust_decided_at TEXT,
        trust_identity TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        CHECK (trust_status != 'trusted' OR (
            trust_identity IS NOT NULL AND length(trust_identity) > 0
            AND trust_decided_at IS NOT NULL AND length(trust_decided_at) > 0
        ))
    )""",
    """CREATE TABLE workspace_repositories (
        workspace_id INTEGER NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
        repository_id INTEGER NOT NULL REFERENCES repositories(id) ON DELETE CASCADE,
        is_favorite INTEGER NOT NULL DEFAULT 0 CHECK (is_favorite IN (0, 1)),
        sort_order INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        PRIMARY KEY (workspace_id, repository_id)
    )""",
    """CREATE TABLE operations (
        id INTEGER PRIMARY KEY,
        repository_id INTEGER REFERENCES repositories(id) ON DELETE SET NULL,
        repository_name TEXT,
        operation_type TEXT NOT NULL,
        command TEXT,
        status TEXT NOT NULL CHECK (status IN (
            'pending', 'running', 'succeeded', 'failed', 'cancelled',
            'rejected', 'interrupted', 'indeterminate'
        )),
        exit_code INTEGER,
        message TEXT,
        started_at TEXT NOT NULL,
        finished_at TEXT,
        duration_ms INTEGER CHECK (duration_ms >= 0)
    )""",
    """CREATE TABLE repository_metadata (
        repository_id INTEGER PRIMARY KEY
            REFERENCES repositories(id) ON DELETE CASCADE,
        last_fetch_at TEXT,
        last_pull_at TEXT,
        last_push_at TEXT,
        last_accessed_at TEXT,
        last_scan_at TEXT
    )""",
    """CREATE TABLE preferences (
        key TEXT PRIMARY KEY NOT NULL,
        value TEXT NOT NULL CHECK (json_valid(value)),
        updated_at TEXT NOT NULL
    )""",
    "CREATE INDEX idx_associations_repository ON workspace_repositories(repository_id)",
    "CREATE INDEX idx_associations_order "
    "ON workspace_repositories(workspace_id, sort_order)",
    "CREATE INDEX idx_operations_repository ON operations(repository_id)",
    "CREATE INDEX idx_operations_started ON operations(started_at)",
    "CREATE INDEX idx_operations_status ON operations(status)",
    "CREATE INDEX idx_operations_type ON operations(operation_type)",
)


def apply(connection: sqlite3.Connection, now: str) -> None:
    """Create and seed the initial schema inside the caller's transaction."""
    for statement in STATEMENTS:
        connection.execute(statement)

    cursor = connection.execute(
        """INSERT INTO workspaces
        (name, normalized_name, sort_order, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?)""",
        ("General", "general", 0, now, now),
    )
    defaults = {**DEFAULT_PREFERENCES, "workspace.active_id": cursor.lastrowid}
    connection.executemany(
        "INSERT INTO preferences (key, value, updated_at) VALUES (?, ?, ?)",
        [
            (key, json.dumps(value, ensure_ascii=False), now)
            for key, value in defaults.items()
        ],
    )
