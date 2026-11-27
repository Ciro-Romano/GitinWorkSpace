"""Read-only application-wide operation history, without command arguments."""

from pathlib import Path

from backend.application.repositories.catalog import CatalogError
from backend.infrastructure.persistence.sqlite.database import database_connection

STATUSES = frozenset(
    {
        "pending",
        "running",
        "succeeded",
        "failed",
        "cancelled",
        "rejected",
        "interrupted",
        "indeterminate",
    }
)


def list_operations(
    database: Path,
    status: str = "",
    query: str = "",
    before: int = 0,
    limit: int = 50,
) -> dict:
    """Return recent records using a bounded, exclusive ID cursor."""
    if not isinstance(status, str) or (status and status not in STATUSES):
        raise CatalogError("Estado de operación inválido.")
    if not isinstance(query, str) or len(query) > 200:
        raise CatalogError("Búsqueda inválida.")
    if type(before) is not int or not 0 <= before <= 2**63 - 1:
        raise CatalogError("Cursor inválido.")
    if type(limit) is not int or not 1 <= limit <= 50:
        raise CatalogError("Límite inválido.")
    clauses = []
    parameters = []
    if status:
        clauses.append("status = ?")
        parameters.append(status)
    if query.strip():
        clauses.append(
            "(instr(lower(coalesce(repository_name, '')), lower(?)) > 0 "
            "OR instr(lower(operation_type), lower(?)) > 0)"
        )
        parameters.extend([query.strip(), query.strip()])
    if before:
        clauses.append("id < ?")
        parameters.append(before)
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    with database_connection(database) as connection:
        rows = connection.execute(
            "SELECT id, repository_id, repository_name, operation_type, status, "
            "started_at, finished_at, duration_ms, exit_code FROM operations"
            + where
            + " ORDER BY id DESC LIMIT ?",
            (*parameters, limit + 1),
        ).fetchall()
    return {
        "items": [dict(row) for row in rows[:limit]],
        "next_before": rows[limit - 1]["id"] if len(rows) > limit else None,
    }
