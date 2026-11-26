"""Local catalog; registration never invokes Git or grants trust."""

import os
from datetime import UTC, datetime
from pathlib import Path

from backend.infrastructure.persistence.sqlite.database import database_connection


class CatalogError(ValueError):
    """A repository could not be registered."""


def list_catalog(database: Path) -> dict:
    """Return the initial General workspace and its repositories."""
    with database_connection(database) as connection:
        workspace = connection.execute(
            "SELECT id, name FROM workspaces WHERE normalized_name = ?", ("general",)
        ).fetchone()
        if workspace is None:
            raise CatalogError("No se encontró el espacio General.")
        rows = connection.execute(
            "SELECT r.id, r.name, r.path, r.trust_status, a.is_favorite "
            "FROM repositories r JOIN workspace_repositories a "
            "ON a.repository_id = r.id WHERE a.workspace_id = ? "
            "ORDER BY a.sort_order, r.id",
            (workspace["id"],),
        ).fetchall()
        return {"workspace": dict(workspace), "repositories": [dict(r) for r in rows]}


def register_repository(database: Path, selected: Path) -> int:
    """Register a candidate regular worktree with explicit pending trust."""
    try:
        root = selected.resolve(strict=True)
        marker = root / ".git"
        if not root.is_dir() or not marker.is_dir() or marker.is_symlink():
            raise CatalogError("Seleccioná la raíz de un repositorio Git convencional.")
        if marker.resolve(strict=True) != marker:
            raise CatalogError("El directorio Git redirigido no está admitido todavía.")
        if not (marker / "HEAD").is_file() or not (marker / "objects").is_dir():
            raise CatalogError("No se encontró una estructura Git convencional.")
    except (OSError, RuntimeError) as exc:
        raise CatalogError("No se pudo acceder a la carpeta seleccionada.") from exc

    normalized = os.path.normcase(str(root))
    now = datetime.now(UTC).isoformat()
    with database_connection(database) as connection:
        connection.execute("BEGIN IMMEDIATE")
        try:
            workspace = connection.execute(
                "SELECT id FROM workspaces WHERE normalized_name = ?", ("general",)
            ).fetchone()
            if workspace is None:
                raise CatalogError("No se encontró el espacio General.")
            wid = workspace["id"]
            connection.execute(
                "INSERT INTO repositories "
                "(name, path, normalized_path, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?) ON CONFLICT(normalized_path) DO NOTHING",
                (root.name, str(root), normalized, now, now),
            )
            rid = connection.execute(
                "SELECT id FROM repositories WHERE normalized_path = ?", (normalized,)
            ).fetchone()[0]
            connection.execute(
                "INSERT INTO workspace_repositories "
                "(workspace_id, repository_id, sort_order, created_at) "
                "VALUES (?, ?, (SELECT COALESCE(MAX(sort_order), -1) + 1 "
                "FROM workspace_repositories WHERE workspace_id = ?), ?) "
                "ON CONFLICT(workspace_id, repository_id) DO NOTHING",
                (wid, rid, wid, now),
            )
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
    return rid
