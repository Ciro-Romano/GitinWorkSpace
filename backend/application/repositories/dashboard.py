"""Read-only dashboard summaries; no network requests or new persistence."""

import re
from pathlib import Path

from backend.application.repositories.catalog import CatalogError, active_workspace
from backend.application.repositories.inspection import _run, _trusted_query
from backend.infrastructure.persistence.sqlite.database import database_connection


def parse_summary(raw: bytes) -> dict:
    """Read porcelain v2 -z headers and count entries without exposing paths."""
    branch = None
    upstream = None
    ahead = behind = None
    files = conflicts = 0
    for record in raw.split(b"\0"):
        if record.startswith(b"# branch.head "):
            branch = record[14:].decode("utf-8", errors="replace")
        elif record.startswith(b"# branch.upstream "):
            upstream = record[18:].decode("utf-8", errors="replace")
        elif record.startswith(b"# branch.ab "):
            match = re.fullmatch(rb"# branch\.ab \+(\d+) -(\d+)", record)
            if match:
                ahead, behind = map(int, match.groups())
        elif record.startswith((b"1 ", b"? ", b"u ")):
            files += 1
            conflicts += int(record.startswith(b"u "))
        elif record and not record.startswith(b"# "):
            raise CatalogError("Respuesta de estado Git no reconocida.")
    if branch is None:
        raise CatalogError("Git no devolvió información de rama.")
    if upstream is None:
        ahead = behind = None
    return {
        "branch": branch,
        "upstream": upstream,
        "ahead": ahead,
        "behind": behind,
        "files": files,
        "conflicts": conflicts,
    }


def repository_summary(database: Path, repository_id: int) -> dict:
    """Use the existing trust/identity guard and a single status command."""
    with _trusted_query(database, repository_id) as (root, executable):
        return parse_summary(
            _run(
                root,
                executable,
                [
                    "status",
                    "--porcelain=v2",
                    "-z",
                    "--branch",
                    "--ahead-behind",
                    "--untracked-files=all",
                    "--ignore-submodules=all",
                    "--no-renames",
                ],
            )
        )


def recent_activity(database: Path) -> list[dict]:
    """Return the latest 12 operations for registered active-workspace repositories."""
    with database_connection(database) as connection:
        rows = connection.execute(
            "SELECT o.id, o.repository_id, r.name AS repository_name, "
            "o.operation_type, o.status, o.started_at "
            "FROM operations o JOIN repositories r ON r.id = o.repository_id "
            "JOIN workspace_repositories a ON a.repository_id = r.id "
            "WHERE a.workspace_id = ? ORDER BY o.id DESC LIMIT 12",
            (active_workspace(connection)["id"],),
        ).fetchall()
    return [dict(row) for row in rows]
