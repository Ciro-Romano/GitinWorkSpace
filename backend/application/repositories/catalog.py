"""Local catalog; registration never invokes Git or grants trust."""

import json
import os
import sqlite3
import unicodedata
from datetime import UTC, datetime
from pathlib import Path

from backend.application.preferences import forget_repository, last_repository
from backend.infrastructure.persistence.sqlite.database import database_connection


class CatalogError(ValueError):
    """A repository could not be registered."""


def active_workspace(connection: sqlite3.Connection) -> sqlite3.Row:
    row = connection.execute(
        "SELECT w.id, w.name FROM workspaces w JOIN preferences p "
        "ON w.id = json_extract(p.value, '$') WHERE p.key = 'workspace.active_id'"
    ).fetchone()
    if row is None:
        row = connection.execute(
            "SELECT id, name FROM workspaces WHERE normalized_name = 'general'"
        ).fetchone()
    if row is None:
        raise CatalogError("No se encontró el espacio General.")
    return row


def list_catalog(database: Path) -> dict:
    """Return the active workspace, selector options and its repositories."""
    with database_connection(database) as connection:
        connection.execute("BEGIN")
        workspace = active_workspace(connection)
        spaces = connection.execute(
            "SELECT w.id, w.name, COUNT(a.repository_id) AS repository_count "
            "FROM workspaces w LEFT JOIN workspace_repositories a "
            "ON a.workspace_id = w.id GROUP BY w.id ORDER BY w.sort_order, w.id"
        ).fetchall()
        rows = connection.execute(
            "SELECT r.id, r.name, r.path, r.trust_status, a.is_favorite "
            "FROM repositories r JOIN workspace_repositories a "
            "ON a.repository_id = r.id WHERE a.workspace_id = ? "
            "ORDER BY a.sort_order, r.id",
            (workspace["id"],),
        ).fetchall()
        available = connection.execute(
            "SELECT id, name, path FROM repositories WHERE NOT EXISTS "
            "(SELECT 1 FROM workspace_repositories a WHERE a.repository_id = "
            "repositories.id AND a.workspace_id = ?) ORDER BY name, id",
            (workspace["id"],),
        ).fetchall()
        return {
            "workspace": dict(workspace),
            "last_repository_id": last_repository(connection, workspace["id"]),
            "workspaces": [dict(w) for w in spaces],
            "repositories": [dict(r) for r in rows],
            "available_repositories": [dict(r) for r in available],
        }


def set_favorite(
    database: Path, workspace_id: int, repository_id: int, favorite: bool
) -> None:
    """Set the favorite flag for a member of the active workspace only."""
    if (
        type(workspace_id) is not int
        or type(repository_id) is not int
        or type(favorite) is not bool
    ):
        raise CatalogError("Datos de favorito inválidos.")
    with database_connection(database) as connection:
        connection.execute("BEGIN IMMEDIATE")
        try:
            if active_workspace(connection)["id"] != workspace_id:
                raise CatalogError("El espacio activo cambió. Actualizá el catálogo.")
            cursor = connection.execute(
                "UPDATE workspace_repositories SET is_favorite=? "
                "WHERE workspace_id=? AND repository_id=?",
                (int(favorite), workspace_id, repository_id),
            )
            if cursor.rowcount != 1:
                raise CatalogError("El repositorio no pertenece al espacio activo.")
            connection.commit()
        except BaseException:
            connection.rollback()
            raise


def _workspace_name(name: str) -> tuple[str, str]:
    if not isinstance(name, str):
        raise CatalogError("Nombre de espacio inválido.")
    clean = unicodedata.normalize("NFKC", name).strip()
    if (
        not clean
        or len(clean) > 60
        or any(unicodedata.category(c).startswith("C") for c in clean)
    ):
        raise CatalogError("Ingresá un nombre válido de hasta 60 caracteres.")
    return clean, clean.casefold()


def _set_active(connection: sqlite3.Connection, wid: int, now: str) -> None:
    connection.execute(
        "INSERT INTO preferences(key, value, updated_at) VALUES (?, ?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value=excluded.value, "
        "updated_at=excluded.updated_at",
        ("workspace.active_id", json.dumps(wid), now),
    )


def _associate(connection: sqlite3.Connection, wid: int, rid: int, now: str) -> None:
    connection.execute(
        "INSERT INTO workspace_repositories "
        "(workspace_id, repository_id, sort_order, created_at) "
        "VALUES (?, ?, (SELECT COALESCE(MAX(sort_order), -1) + 1 "
        "FROM workspace_repositories WHERE workspace_id = ?), ?) "
        "ON CONFLICT(workspace_id, repository_id) DO NOTHING",
        (wid, rid, wid, now),
    )


def manage_workspace(
    database: Path,
    action: str,
    workspace_id: int = 0,
    name: str = "",
    repository_id: int = 0,
) -> None:
    """Mutate only catalog metadata; never invoke Git or touch repository files."""
    if type(workspace_id) is not int or type(repository_id) is not int:
        raise CatalogError("Identificador inválido.")
    now = datetime.now(UTC).isoformat()
    with database_connection(database) as connection:
        connection.execute("BEGIN IMMEDIATE")
        try:
            if action == "create":
                clean, normalized = _workspace_name(name)
                cursor = connection.execute(
                    "INSERT INTO workspaces(name, normalized_name, sort_order, "
                    "created_at, updated_at) VALUES (?, ?, (SELECT "
                    "COALESCE(MAX(sort_order), -1) + 1 FROM workspaces), ?, ?)",
                    (clean, normalized, now, now),
                )
                _set_active(connection, cursor.lastrowid, now)
            else:
                workspace = connection.execute(
                    "SELECT id, normalized_name FROM workspaces WHERE id = ?",
                    (workspace_id,),
                ).fetchone()
                if workspace is None:
                    raise CatalogError("El espacio de trabajo no existe.")
                if action == "switch":
                    _set_active(connection, workspace_id, now)
                elif action in ("rename", "delete"):
                    if workspace["normalized_name"] == "general":
                        raise CatalogError("El espacio General está protegido.")
                    if action == "rename":
                        clean, normalized = _workspace_name(name)
                        connection.execute(
                            "UPDATE workspaces SET name=?, normalized_name=?, "
                            "updated_at=? WHERE id=?",
                            (clean, normalized, now, workspace_id),
                        )
                    else:
                        if connection.execute(
                            "SELECT 1 FROM workspace_repositories WHERE workspace_id=?",
                            (workspace_id,),
                        ).fetchone():
                            raise CatalogError(
                                "Quitá los repositorios antes de eliminar."
                            )
                        if active_workspace(connection)["id"] == workspace_id:
                            general = connection.execute(
                                "SELECT id FROM workspaces "
                                "WHERE normalized_name='general'"
                            ).fetchone()
                            _set_active(connection, general["id"], now)
                        forget_repository(connection, workspace_id)
                        connection.execute(
                            "DELETE FROM workspaces WHERE id=?", (workspace_id,)
                        )
                elif action in ("attach", "detach"):
                    if not connection.execute(
                        "SELECT 1 FROM repositories WHERE id=?", (repository_id,)
                    ).fetchone():
                        raise CatalogError("El repositorio no existe.")
                    if action == "attach":
                        _associate(connection, workspace_id, repository_id, now)
                    else:
                        if not connection.execute(
                            "SELECT 1 FROM workspace_repositories "
                            "WHERE repository_id=? "
                            "AND workspace_id<>?",
                            (repository_id, workspace_id),
                        ).fetchone():
                            raise CatalogError(
                                "Agregá el repositorio a otro espacio "
                                "antes de quitarlo."
                            )
                        forget_repository(connection, workspace_id, repository_id)
                        connection.execute(
                            "DELETE FROM workspace_repositories WHERE workspace_id=? "
                            "AND repository_id=?",
                            (workspace_id, repository_id),
                        )
                else:
                    raise CatalogError("Operación de espacio no admitida.")
            connection.commit()
        except sqlite3.IntegrityError as exc:
            connection.rollback()
            raise CatalogError(
                "El nombre ya existe o los datos no son válidos."
            ) from exc
        except BaseException:
            connection.rollback()
            raise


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
            wid = active_workspace(connection)["id"]
            connection.execute(
                "INSERT INTO repositories "
                "(name, path, normalized_path, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?) ON CONFLICT(normalized_path) DO NOTHING",
                (root.name, str(root), normalized, now, now),
            )
            rid = connection.execute(
                "SELECT id FROM repositories WHERE normalized_path = ?", (normalized,)
            ).fetchone()[0]
            _associate(connection, wid, rid, now)
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
    return rid
