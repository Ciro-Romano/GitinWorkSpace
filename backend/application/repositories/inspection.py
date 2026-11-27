"""Initial trusted-repository inspection, limited to conventional worktrees."""

import json
import os
import stat
import subprocess
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.concurrency import repository_gate
from backend.infrastructure.git.installation import find_git
from backend.infrastructure.persistence.sqlite.database import database_connection

_MAX_OUTPUT = 2_000_000
_CORE_KEYS = {
    "core.repositoryformatversion",
    "core.filemode",
    "core.bare",
    "core.logallrefupdates",
    "core.ignorecase",
    "core.precomposeunicode",
    "core.symlinks",
    "core.autocrlf",
    "core.eol",
    "core.longpaths",
    "core.quotepath",
    "core.safecrlf",
    "core.fsmonitor",
    "core.untrackedcache",
}


def _metadata_entry(path: Path, *, directory: bool, required: bool = False) -> None:
    """Refuse redirected or non-conventional metadata, including Windows junctions."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        if required:
            raise CatalogError("Faltan metadatos Git obligatorios.") from None
        return
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    reparse = getattr(info, "st_file_attributes", 0) & getattr(
        stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0
    )
    if reparse or not expected(info.st_mode) or path.resolve(strict=True) != path:
        raise CatalogError("Metadatos Git redirigidos o no convencionales.")
    if not directory and info.st_nlink != 1:
        raise CatalogError("Metadatos Git con enlaces físicos no admitidos.")


def _check_metadata(marker: Path) -> None:
    for name in (
        "commondir",
        "gitdir",
        "config.worktree",
        "info/grafts",
        "objects/info/alternates",
        "objects/info/http-alternates",
    ):
        if os.path.lexists(marker / name):
            raise CatalogError("Metadatos Git externos o alternativos no admitidos.")
    for name in ("HEAD", "config"):
        _metadata_entry(marker / name, directory=False, required=True)
    for name in ("objects", "refs"):
        _metadata_entry(marker / name, directory=True, required=True)
    for name in (
        "objects/info",
        "objects/pack",
        "refs/heads",
        "refs/tags",
        "refs/remotes",
        "logs",
        "info",
    ):
        _metadata_entry(marker / name, directory=True)
    for name in ("index", "packed-refs", "shallow", "FETCH_HEAD", "ORIG_HEAD"):
        _metadata_entry(marker / name, directory=False)
    if (marker / "config").stat().st_size > _MAX_OUTPUT:
        raise CatalogError("La configuración Git supera el límite admitido.")


def _identity(root: Path) -> str:
    marker = root / ".git"
    try:
        if (
            root.resolve(strict=True) != root
            or not root.is_dir()
            or marker.resolve(strict=True) != marker
            or not marker.is_dir()
            or marker.is_symlink()
            or (marker / "commondir").exists()
            or not (marker / "HEAD").is_file()
            or not (marker / "objects").is_dir()
            or (marker / "config").is_symlink()
        ):
            raise CatalogError("La estructura del repositorio no está admitida.")
        _metadata_entry(root, directory=True, required=True)
        _metadata_entry(marker, directory=True, required=True)
        _check_metadata(marker)
        ids = [(p.stat().st_dev, p.stat().st_ino) for p in (root, marker)]
        if any(not inode for _, inode in ids):
            raise CatalogError("No se pudo verificar la identidad del repositorio.")
        return json.dumps(ids, separators=(",", ":"))
    except (OSError, RuntimeError) as exc:
        raise CatalogError("No se pudo verificar el repositorio.") from exc


def _row(connection, repository_id: int):
    if type(repository_id) is not int or repository_id <= 0:
        raise CatalogError("Identificador inválido.")
    row = connection.execute(
        "SELECT * FROM repositories WHERE id = ?", (repository_id,)
    ).fetchone()
    if row is None:
        raise CatalogError("Repositorio no registrado.")
    return row


def set_trust(database: Path, repository_id: int, decision: str) -> None:
    """Persist an explicit trust decision; do not execute Git."""
    if decision not in ("trusted", "restricted"):
        raise CatalogError("Decisión de confianza inválida.")
    with database_connection(database) as connection:
        root = Path(_row(connection, repository_id)["path"])
        with repository_gate.reserve(root):
            row = _row(connection, repository_id)
            identity = _identity(Path(row["path"])) if decision == "trusted" else None
            now = datetime.now(UTC).isoformat()
            connection.execute(
                "UPDATE repositories SET trust_status = ?, trust_identity = ?, "
                "trust_decided_at = ?, updated_at = ? WHERE id = ?",
                (decision, identity, now, now, repository_id),
            )


def _invalidate(connection, repository_id: int) -> None:
    connection.execute(
        "UPDATE repositories SET trust_status = 'pending', trust_identity = NULL, "
        "trust_decided_at = NULL, updated_at = ? WHERE id = ?",
        (datetime.now(UTC).isoformat(), repository_id),
    )


def _isolated_env(executable: Path) -> dict[str, str]:
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper() in {"SYSTEMROOT", "WINDIR", "TEMP", "TMP", "TMPDIR"}
    }
    env.update(
        {
            "PATH": str(executable.parent),
            "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_OPTIONAL_LOCKS": "0",
            "GIT_LITERAL_PATHSPECS": "1",
            "GIT_PROTOCOL_FROM_USER": "0",
            "GIT_ALLOW_PROTOCOL": "",
        }
    )
    return env


def _run(
    root: Path, executable: Path, args: list[str], *, write: bool = False
) -> bytes:
    command = [
        str(executable),
        "--no-pager",
        "--no-optional-locks",
        f"--git-dir={root / '.git'}",
        f"--work-tree={root}",
        "-c",
        "core.fsmonitor=false",
        "-c",
        "core.untrackedCache=false",
        "-c",
        "gc.auto=0",
        "-c",
        "maintenance.auto=false",
        *args,
    ]
    return _capture(command, root, _isolated_env(executable), write=write)


def _capture(
    command: list[str], cwd: Path, env: dict[str, str], *, write: bool = False
) -> bytes:
    try:
        with TemporaryFile() as output:
            result = subprocess.run(
                command,
                cwd=cwd,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=subprocess.DEVNULL,
                timeout=10,
                check=False,
                shell=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if result.returncode:
                raise CatalogError(
                    "Git no pudo completar la operación. Actualizá el estado."
                    if write
                    else "Git no pudo completar la consulta de lectura."
                )
            output.seek(0)
            data = output.read(_MAX_OUTPUT + 1)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise CatalogError(
            "No se pudo confirmar el resultado. Actualizá el estado."
            if write
            else "No se pudo completar la consulta de Git."
        ) from exc
    if len(data) > _MAX_OUTPUT:
        raise CatalogError("La consulta supera el límite de salida admitido.")
    return data


def _check_config(root: Path, executable: Path) -> None:
    # Do not start Git in the target repository before validating its config.
    # --file + --no-includes reads only the specified file; the explicit neutral
    # Git directory prevents accidental discovery in a parent directory.
    with TemporaryDirectory(prefix="gitin-config-") as directory:
        neutral = Path(directory)
        keys = _capture(
            [
                str(executable),
                f"--git-dir={neutral / 'absent'}",
                "--no-pager",
                "config",
                "--file",
                str(root / ".git" / "config"),
                "--no-includes",
                "--name-only",
                "--null",
                "--list",
            ],
            neutral,
            _isolated_env(executable),
        )
    for raw in keys.split(b"\0"):
        key = raw.decode("utf-8", errors="replace").lower()
        if not key or key in _CORE_KEYS:
            continue
        if key.startswith(("branch.", "user.", "pull.", "push.", "commit.", "init.")):
            continue
        if key.startswith("remote.") and key.rsplit(".", 1)[-1] in {
            "url",
            "pushurl",
            "fetch",
            "push",
            "tagopt",
            "prune",
        }:
            continue
        raise CatalogError(
            "Configuración Git no admitida por el perfil de lectura inicial."
        )


def parse_status(raw: bytes) -> dict:
    """Parse porcelain v1 -z, including the second path of renames."""
    records = raw.decode("utf-8", errors="replace").split("\0")
    branch = None
    files = []
    i = 0
    while i < len(records):
        record = records[i]
        i += 1
        if record.startswith("## "):
            header = record[3:]
            branch = header.split("...", 1)[0]
        elif record:
            if len(record) < 4 or record[2] != " ":
                raise CatalogError("Respuesta de estado Git no reconocida.")
            code = record[:2]
            item = {"code": code, "path": record[3:], "original_path": None}
            if "R" in code or "C" in code:
                if i >= len(records) or not records[i]:
                    raise CatalogError("Respuesta Git incompleta.")
                item["original_path"] = records[i]
                i += 1
            files.append(item)
    if branch is None:
        raise CatalogError("Git no devolvió información de rama.")
    if branch.startswith("No commits yet on "):
        branch = branch.removeprefix("No commits yet on ")
    return {"branch": branch, "files": files, "clean": not files}


@contextmanager
def _trusted_query(database: Path, repository_id: int):
    """Exclude concurrent access to this worktree and recheck its identity."""
    with database_connection(database) as connection:
        root = Path(_row(connection, repository_id)["path"])
        with repository_gate.reserve(root):
            row = _row(connection, repository_id)
            if row["trust_status"] != "trusted":
                raise CatalogError("Autorizá el repositorio antes de consultar Git.")
            root = Path(row["path"])
            try:
                identity = _identity(root)
            except CatalogError:
                _invalidate(connection, repository_id)
                raise
            if identity != row["trust_identity"]:
                _invalidate(connection, repository_id)
                raise CatalogError(
                    "Cambió la identidad del repositorio. Autorizalo nuevamente."
                )
            executable = find_git()
            if executable is None:
                raise CatalogError("No se encontró Git.")
            if executable.is_relative_to(root):
                raise CatalogError("Git no puede ejecutarse desde el repositorio.")
            _check_config(root, executable)
            try:
                yield root, executable
            finally:
                try:
                    unchanged = _identity(root) == identity
                except CatalogError:
                    unchanged = False
                if not unchanged:
                    _invalidate(connection, repository_id)
                    raise CatalogError("Cambió la identidad durante la consulta.")


def _status(root: Path, executable: Path) -> dict:
    return parse_status(
        _run(
            root,
            executable,
            [
                "status",
                "--porcelain=v1",
                "-z",
                "--branch",
                "--untracked-files=all",
                "--ignore-submodules=all",
                "--no-renames",
            ],
        )
    )


def inspect_repository(database: Path, repository_id: int) -> dict:
    """Return branch and working-tree status after verifying persisted trust."""
    with _trusted_query(database, repository_id) as (root, executable):
        return _status(root, executable)


def inspect_diff(database: Path, repository_id: int, path: str, area: str) -> dict:
    """Read a diff for a currently changed, tracked path only."""
    if type(path) is not str or not path or "\0" in path or len(path) > 32768:
        raise CatalogError("Ruta de archivo inválida.")
    if area not in ("staged", "unstaged"):
        raise CatalogError("Área de cambios inválida.")
    with _trusted_query(database, repository_id) as (root, executable):
        status = _status(root, executable)
        file = next((f for f in status["files"] if f["path"] == path), None)
        if file is None:
            raise CatalogError("El archivo ya no figura entre los cambios.")
        code = file["code"]
        if code == "??" or code in {"DD", "AU", "UD", "UA", "DU", "AA", "UU"}:
            raise CatalogError(
                "Vista de diferencias aún no disponible para este archivo."
            )
        if code[0 if area == "staged" else 1] == " ":
            raise CatalogError("No hay cambios en el área seleccionada.")
        args = [
            "diff",
            "--no-ext-diff",
            "--no-textconv",
            "--no-color",
            "--no-renames",
            "--ignore-submodules=all",
            "--no-relative",
        ]
        if area == "staged":
            args.append("--cached")
        raw = _run(root, executable, [*args, "--", path])
        return {"path": path, "area": area, "text": raw.decode("utf-8", "replace")}


def inspect_history(
    database: Path, repository_id: int, scope: str = "head", limit: int = 50
) -> dict:
    """Return a bounded, topologically ordered DAG and local reference labels."""
    if (
        scope not in ("head", "all")
        or type(limit) is not int
        or limit not in (50, 100, 200)
    ):
        raise CatalogError("Alcance o límite del historial inválido.")
    with _trusted_query(database, repository_id) as (root, executable):
        status = _status(root, executable)
        head = None
        try:
            head = (
                _run(root, executable, ["rev-parse", "--verify", "HEAD^{commit}"])
                .decode("ascii")
                .strip()
            )
        except CatalogError:
            raw = _run(
                root,
                executable,
                [
                    "status",
                    "--porcelain=v1",
                    "-z",
                    "--branch",
                    "--untracked-files=no",
                    "--ignore-submodules=all",
                    "--no-renames",
                ],
            )
            if not raw.startswith(b"## No commits yet on "):
                raise
        refs = {}
        raw_refs = _run(
            root,
            executable,
            [
                "--no-replace-objects",
                "for-each-ref",
                "--format=%(refname)%00%(objectname)%00%(objecttype)"
                "%00%(*objectname)%00%(*objecttype)%00%(symref)",
                "refs/heads/",
                "refs/remotes/",
                "refs/tags/",
            ],
        )
        for line in raw_refs.split(b"\n"):
            if not line:
                continue
            ref, oid, kind, peeled, peeled_kind, symbolic = line.decode(
                "utf-8", "replace"
            ).split("\0")
            if symbolic:
                continue
            target = (
                oid if kind == "commit" else peeled if peeled_kind == "commit" else None
            )
            if target is None:
                continue
            for prefix, label in (
                ("refs/heads/", "local"),
                ("refs/remotes/", "remote"),
                ("refs/tags/", "tag"),
            ):
                if ref.startswith(prefix):
                    refs.setdefault(target, []).append(
                        {
                            "name": ref.removeprefix(prefix),
                            "kind": label,
                        }
                    )
                    break
        revisions = ["--branches", "--remotes", "--tags"] if scope == "all" else []
        if head:
            revisions.append(head)
        commits = []
        if revisions:
            raw = _run(
                root,
                executable,
                [
                    "--no-replace-objects",
                    "log",
                    f"-{limit + 1}",
                    "--topo-order",
                    "-z",
                    "--no-show-signature",
                    "--no-notes",
                    "--no-decorate",
                    "--no-color",
                    "--no-patch",
                    "--format=%H%x00%P%x00%an%x00%aI%x00%s",
                    *revisions,
                    "--",
                ],
            )
            fields = raw.decode("utf-8", "replace").split("\0")
            if fields[-1] == "":
                fields.pop()
            if len(fields) % 5:
                raise CatalogError("Respuesta de historial Git no reconocida.")
            for i in range(0, len(fields), 5):
                oid, parents, author, date, subject = fields[i : i + 5]
                commits.append(
                    {
                        "hash": oid,
                        "parents": parents.split(),
                        "author": author,
                        "date": date,
                        "subject": subject,
                        "refs": refs.get(oid, []),
                    }
                )
        shallow = (
            _run(root, executable, ["rev-parse", "--is-shallow-repository"]).strip()
            == b"true"
        )
        return {
            "branch": status["branch"],
            "head": head,
            "scope": scope,
            "limit": limit,
            "commits": commits[:limit],
            "has_more": len(commits) > limit,
            "shallow": shallow,
        }
