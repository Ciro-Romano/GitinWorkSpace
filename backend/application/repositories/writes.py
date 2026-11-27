"""Conservative local index and commit operations for authorized worktrees."""

import hashlib
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.identity import _read_identity
from backend.application.repositories.inspection import (
    _run,
    _status,
    _trusted_query,
)
from backend.infrastructure.persistence.sqlite.database import database_connection

_CONFLICTS = {"DD", "AU", "UD", "UA", "DU", "AA", "UU"}


def _write_checks(root: Path, git: Path) -> None:
    marker = root / ".git"
    for name in (
        "MERGE_HEAD",
        "CHERRY_PICK_HEAD",
        "REVERT_HEAD",
        "REBASE_HEAD",
        "rebase-merge",
        "rebase-apply",
        "sequencer",
        "BISECT_START",
        "index.lock",
        "HEAD.lock",
        "config.lock",
    ):
        if (marker / name).exists():
            raise CatalogError("Hay una operación Git en curso o un bloqueo.")
    if (root / ".gitmodules").exists():
        raise CatalogError("Las escrituras con submódulos aún no están admitidas.")
    index = _run(root, git, ["ls-files", "--stage", "-z"])
    if any(line.startswith(b"160000 ") for line in index.split(b"\0")):
        raise CatalogError("Las escrituras con submódulos aún no están admitidas.")
    hooks = marker / "hooks"
    if hooks.is_symlink() or (hooks.exists() and hooks.resolve() != hooks):
        raise CatalogError("Directorio de hooks redirigido no admitido.")
    if hooks.is_dir() and any(not p.name.endswith(".sample") for p in hooks.iterdir()):
        raise CatalogError("Repositorio con hooks activos: escritura no admitida.")
    config = _run(
        root,
        git,
        [
            "config",
            "--local",
            "--no-includes",
            "--name-only",
            "--null",
            "--list",
        ],
    )
    for key in config.decode("utf-8", "replace").lower().split("\0"):
        if key.startswith("commit.") or (
            key.startswith("user.") and key not in {"user.name", "user.email"}
        ):
            raise CatalogError("Configuración de commit no admitida todavía.")
    if _status(root, git)["branch"] == "HEAD (no branch)":
        raise CatalogError("No se admiten escrituras en detached HEAD.")
    # Check symbolic HEAD directly, including unborn branches.
    _run(root, git, ["symbolic-ref", "--quiet", "HEAD"])


def _snapshot(root: Path, git: Path) -> dict:
    status = _status(root, git)
    if any(f["code"] in _CONFLICTS for f in status["files"]):
        raise CatalogError("Resolvé los conflictos antes de continuar.")
    index = _run(root, git, ["ls-files", "--stage", "-z"])
    head_ref = _run(root, git, ["symbolic-ref", "--quiet", "HEAD"])
    try:
        head = _run(root, git, ["rev-parse", "--verify", "HEAD^{commit}"])
    except CatalogError:
        raw = _run(root, git, ["status", "--porcelain=v1", "-z", "--branch"])
        if not raw.startswith(b"## No commits yet on "):
            raise
        head = b"unborn"
    staged = _run(root, git, ["diff", "--cached", "--name-only", "-z", "--no-renames"])
    paths = [p for p in staged.decode("utf-8", "strict").split("\0") if p]
    digest = hashlib.sha256()
    identity = _read_identity(root, git)
    if not identity["ready"]:
        raise CatalogError("Configurá la identidad Git local del repositorio.")
    for part in (
        index,
        head_ref,
        head,
        staged,
        identity["name"].encode(),
        identity["email"].encode(),
    ):
        digest.update(len(part).to_bytes(8, "big"))
        digest.update(part)
    return {
        "token": digest.hexdigest(),
        "paths": paths,
        "branch": status["branch"],
        "author_name": identity["name"],
        "author_email": identity["email"],
    }


def preview_commit(database: Path, repository_id: int) -> dict:
    """Return the exact staged paths and a fingerprint of the index and HEAD."""
    with _trusted_query(database, repository_id) as (root, git):
        _write_checks(root, git)
        return _snapshot(root, git)


def _selected_path(root: Path, git: Path, path: str, action: str) -> None:
    if type(path) is not str or not path or len(path) > 32768 or "\0" in path:
        raise CatalogError("Ruta inválida.")
    relative = PurePosixPath(path)
    if (
        relative.is_absolute()
        or ".." in relative.parts
        or "\\" in path
        or ":" in path
        or "\ufffd" in path
        or ".git" in relative.parts
    ):
        raise CatalogError("Ruta no admitida.")
    target = root.joinpath(*relative.parts)
    if target.is_dir() or target.is_symlink() or target.resolve() != target:
        raise CatalogError("Solo se admiten archivos convencionales.")
    for parent in target.parents:
        if parent == root:
            break
        if (parent / ".git").exists():
            raise CatalogError("Repositorio anidado no admitido.")
    status = _status(root, git)
    if any(f["code"] in _CONFLICTS for f in status["files"]):
        raise CatalogError("Resolvé los conflictos antes de continuar.")
    file = next((f for f in status["files"] if f["path"] == path), None)
    if file is None:
        raise CatalogError("El archivo ya no figura entre los cambios.")
    code = file["code"]
    if action == "stage" and (code[1] == " " or code == "!!"):
        raise CatalogError("No hay cambios sin preparar en ese archivo.")
    if action == "unstage" and code[0] in " ?!":
        raise CatalogError("El archivo no está preparado.")


def _recorded_write(database, repository_id, root, git, action, args):
    start = datetime.now(UTC).isoformat()
    with database_connection(database) as connection:
        operation = connection.execute(
            "INSERT INTO operations (repository_id, repository_name, operation_type, "
            "command, status, started_at) VALUES (?, ?, ?, ?, 'running', ?)",
            (repository_id, root.name, action, f"git {args[0]}", start),
        ).lastrowid
    outcome = "indeterminate"
    try:
        _run(root, git, args, write=True)
        result = _status(root, git)
        outcome = "succeeded"
        return result
    finally:
        with database_connection(database) as connection:
            connection.execute(
                "UPDATE operations SET status = ?, finished_at = ? WHERE id = ?",
                (outcome, datetime.now(UTC).isoformat(), operation),
            )


def change_index(database: Path, repository_id: int, path: str, action: str) -> dict:
    """Stage or unstage exactly one current change; never discard working files."""
    if action not in ("stage", "unstage"):
        raise CatalogError("Operación de índice inválida.")
    with _trusted_query(database, repository_id) as (root, git):
        _write_checks(root, git)
        _selected_path(root, git, path, action)
        if action == "stage":
            args = ["add", "--", path]
        else:
            try:
                _run(root, git, ["rev-parse", "--verify", "HEAD^{commit}"])
            except CatalogError:
                # In an unborn repository restore has no HEAD source.
                raise CatalogError(
                    "Unstage antes del primer commit no admitido aún."
                ) from None
            args = ["restore", "--staged", "--", path]
        return _recorded_write(database, repository_id, root, git, action, args)


def create_commit(database: Path, repository_id: int, message: str, token: str) -> dict:
    """Commit only the reviewed index, with a local author and no implicit staging."""
    if (
        type(message) is not str
        or not message.strip()
        or len(message) > 4000
        or "\0" in message
    ):
        raise CatalogError("Ingresá un mensaje válido de hasta 4000 caracteres.")
    if type(token) is not str or len(token) != 64:
        raise CatalogError("Confirmación de commit inválida.")
    with _trusted_query(database, repository_id) as (root, git):
        _write_checks(root, git)
        snapshot = _snapshot(root, git)
        if not snapshot["paths"] or snapshot["token"] != token:
            raise CatalogError(
                "Cambió el índice o no hay cambios preparados. Actualizá."
            )
        # No -a, no path arguments, no amend, no bypass of hooks.
        return _recorded_write(
            database,
            repository_id,
            root,
            git,
            "commit",
            [
                "commit",
                "--no-gpg-sign",
                "-m",
                message.strip(),
            ],
        )
