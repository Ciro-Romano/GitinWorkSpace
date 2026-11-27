"""Local, reviewed stash operations; restoration never drops the saved entry."""

import hashlib
import json
import re
from pathlib import Path

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.identity import _read_identity
from backend.application.repositories.inspection import _run, _status, _trusted_query
from backend.application.repositories.writes import _recorded_write, _write_checks

_HASH = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
_SELECTOR = re.compile(r"stash@\{[0-9]+\}\Z")
_CONFLICTS = {"DD", "AU", "UD", "UA", "DU", "AA", "UU"}


def _state(root: Path, git: Path) -> dict:
    status = _status(root, git)
    refs = _run(
        root, git, ["for-each-ref", "--format=%(refname)%00%(symref)", "refs/stash"]
    )
    entries = []
    if refs:
        if refs != b"refs/stash\0\n":
            raise CatalogError("Referencia de stash no admitida.")
        raw = _run(
            root,
            git,
            [
                "reflog",
                "show",
                "-z",
                "--no-notes",
                "--no-show-signature",
                "--no-color",
                "--format=%H%x00%gd%x00%gs%x00%aI%x00%P",
                "refs/stash",
            ],
        )
        fields = raw.decode("utf-8", "strict").split("\0")
        if fields[-1] == "":
            fields.pop()
        if not fields or len(fields) % 5:
            raise CatalogError("Historial de stash no reconocido.")
        for i in range(0, len(fields), 5):
            oid, selector, message, date, parents = fields[i : i + 5]
            hashes = parents.split()
            if (
                not _HASH.fullmatch(oid)
                or not _SELECTOR.fullmatch(selector)
                or selector != f"stash@{{{i // 5}}}"
                or len(hashes) not in (2, 3)
                or not all(_HASH.fullmatch(h) for h in hashes)
            ):
                raise CatalogError("Entrada de stash no admitida.")
            entries.append(
                {
                    "oid": oid,
                    "selector": selector,
                    "message": message,
                    "date": date,
                    "base": hashes[0],
                    "index": hashes[1],
                    "includes_untracked": len(hashes) == 3,
                }
            )
    try:
        head = (
            _run(root, git, ["rev-parse", "--verify", "HEAD^{commit}"]).decode().strip()
        )
    except CatalogError:
        head = None
    if head is not None and not _HASH.fullmatch(head):
        raise CatalogError("Commit activo no reconocido.")
    return {
        "branch": status["branch"],
        "head": head,
        "clean": status["clean"],
        "tracked_count": sum(f["code"] != "??" for f in status["files"]),
        "untracked_count": sum(f["code"] == "??" for f in status["files"]),
        "conflicts": any(f["code"] in _CONFLICTS for f in status["files"]),
        "entries": entries,
    }


def list_stashes(database: Path, repository_id: int) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        return _state(root, git)


def _check_restore(root: Path, git: Path, entry: dict, head: str) -> None:
    # Restore only onto the exact base in this initial release. No implicit merge.
    if entry["base"] != head:
        raise CatalogError("Volvé al commit base del stash para recuperarlo.")
    if entry["includes_untracked"]:
        raise CatalogError(
            "Stash con archivos no rastreados: recuperación no admitida."
        )
    for tree in (entry["oid"], entry["index"]):
        raw = _run(root, git, ["ls-tree", "-r", "-z", tree])
        if any(
            line.startswith(b"160000 ") or line.endswith(b"\t.gitmodules")
            for line in raw.split(b"\0")
        ):
            raise CatalogError("El stash contiene submódulos no admitidos.")
        # A staged addition could collide with a currently ignored file or directory.
        added = _run(
            root,
            git,
            [
                "diff",
                "--no-ext-diff",
                "--no-textconv",
                "--no-renames",
                "--diff-filter=A",
                "--name-only",
                "-z",
                head,
                tree,
                "--",
            ],
        )
        for name in added.decode("utf-8", "strict").split("\0"):
            if not name:
                continue
            target = root / name
            if not target.is_relative_to(root) or target.resolve() != target:
                raise CatalogError("Ruta de recuperación no admitida.")
            if target.exists() or any(p.is_file() for p in target.parents if p != root):
                raise CatalogError("Un archivo existente impide recuperar el stash.")


def _plan(root: Path, git: Path, action: str, selector: str, message: str) -> tuple:
    if type(action) is not str or action not in {"save", "apply", "drop"}:
        raise CatalogError("Operación de stash inválida.")
    if type(selector) is not str or type(message) is not str:
        raise CatalogError("Parámetros de stash inválidos.")
    _write_checks(root, git)
    state = _state(root, git)
    if state["conflicts"]:
        raise CatalogError("Resolvé los conflictos antes de continuar.")
    if not state["head"]:
        raise CatalogError("Creá el primer commit antes de usar stash.")
    entry = None
    fingerprint = []
    if action == "save":
        if (
            selector
            or not message.strip()
            or len(message) > 200
            or any(ord(c) < 32 or ord(c) == 127 for c in message)
        ):
            raise CatalogError(
                "Ingresá una descripción válida de hasta 200 caracteres."
            )
        if not state["tracked_count"]:
            raise CatalogError("No hay cambios rastreados para guardar.")
        # A staged deletion may have been followed by an untracked or ignored
        # replacement at the same path. Restoring HEAD must not overwrite it.
        for file in _status(root, git)["files"]:
            if file["code"][0] == "D":
                target = root / file["path"]
                if (
                    target.exists()
                    or target.is_symlink()
                    or any(p.is_file() for p in target.parents if p != root)
                ):
                    raise CatalogError("Un archivo existente impide guardar el stash.")
        if not _read_identity(root, git)["ready"]:
            raise CatalogError("Configurá la identidad Git local antes de guardar.")
        for args in (
            ["ls-files", "--stage", "-z"],
            ["diff", "--binary", "--no-ext-diff", "--no-textconv", "--no-renames"],
            [
                "diff",
                "--cached",
                "--binary",
                "--no-ext-diff",
                "--no-textconv",
                "--no-renames",
            ],
        ):
            fingerprint.append(hashlib.sha256(_run(root, git, args)).hexdigest())
        args = ["stash", "push", "--message", message.strip()]
    else:
        if message or not _SELECTOR.fullmatch(selector):
            raise CatalogError("Seleccioná una entrada válida.")
        entry = next((e for e in state["entries"] if e["selector"] == selector), None)
        if entry is None:
            raise CatalogError("La entrada de stash ya no existe.")
        if action == "apply":
            if not state["clean"]:
                raise CatalogError("Guardá los cambios actuales antes de recuperar.")
            _check_restore(root, git, entry, state["head"])
            args = ["stash", "apply", "--index", entry["oid"]]
        else:
            args = ["stash", "drop", selector]
    payload = {
        "action": action,
        "selector": selector,
        "message": message,
        "entry": entry,
        "branch": state["branch"],
        "tracked_count": state["tracked_count"],
        "untracked_count": state["untracked_count"],
    }
    token = hashlib.sha256(
        json.dumps([str(root), payload, state, fingerprint], sort_keys=True).encode()
    ).hexdigest()
    return {**payload, "token": token}, args


def preview_stash(
    database: Path, repository_id: int, action: str, selector: str, message: str
) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        return _plan(root, git, action, selector, message)[0]


def execute_stash(
    database: Path,
    repository_id: int,
    action: str,
    selector: str,
    message: str,
    token: str,
) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        preview, args = _plan(root, git, action, selector, message)
        if type(token) is not str or token != preview["token"]:
            raise CatalogError("Cambió el estado del stash. Revisá nuevamente.")
        _recorded_write(database, repository_id, root, git, f"stash_{action}", args)
        return _state(root, git)
