"""Reviewed, non-forced operations on local Git branches."""

import hashlib
import json
import re
from pathlib import Path

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.inspection import _run, _status, _trusted_query
from backend.application.repositories.writes import _recorded_write, _write_checks

_ACTIONS = {"create", "switch", "rename", "delete", "merge"}
_NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./-]{0,199}\Z")
_HASH = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
_CONFLICTS = {"DD", "AU", "UD", "UA", "DU", "AA", "UU"}


def _branches(root: Path, git: Path) -> dict:
    status = _status(root, git)
    raw = _run(
        root,
        git,
        [
            "for-each-ref",
            "--sort=refname",
            "--format=%(refname)%00%(objectname)%00%(symref)%00%(upstream)",
            "refs/heads/",
            "refs/remotes/",
        ],
    )
    local, remote = [], []
    for line in raw.decode("utf-8", "strict").splitlines():
        ref, oid, symbolic, upstream = line.split("\0")
        if not _HASH.fullmatch(oid):
            raise CatalogError("Referencia Git no reconocida.")
        if symbolic:
            continue
        if ref.startswith("refs/heads/"):
            local.append({"name": ref[11:], "oid": oid, "upstream": upstream or None})
        elif ref.startswith("refs/remotes/"):
            remote.append({"name": ref[13:], "oid": oid, "upstream": None})
    active = next((b for b in local if b["name"] == status["branch"]), None)
    return {
        "current": status["branch"],
        "head": active["oid"] if active else None,
        "clean": status["clean"],
        "conflicts": any(f["code"] in _CONFLICTS for f in status["files"]),
        "local": local,
        "remote": remote,
    }


def list_branches(database: Path, repository_id: int) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        return _branches(root, git)


def _name(root: Path, git: Path, name: str) -> None:
    if type(name) is not str or not _NAME.fullmatch(name) or name.upper() == "HEAD":
        raise CatalogError("Nombre de rama no admitido. Usá letras, números, /, - o _.")
    _run(root, git, ["check-ref-format", f"refs/heads/{name}"])


def _new_name(root: Path, git: Path, state: dict, name: str) -> None:
    _name(root, git, name)
    candidate = name.casefold()
    if any(
        candidate == b["name"].casefold()
        or candidate.startswith(b["name"].casefold() + "/")
        or b["name"].casefold().startswith(candidate + "/")
        for b in state["local"]
    ):
        raise CatalogError("El nombre ya existe o se superpone con otra rama.")


def _ancestor(root: Path, git: Path, ancestor: str, descendant: str) -> bool:
    # merge-base (without --is-ancestor) yields a hash on success. Errors fail closed.
    try:
        base = _run(root, git, ["merge-base", ancestor, descendant]).strip().decode()
    except CatalogError:
        return False
    return base == ancestor


def _check_tree(root: Path, git: Path, oid: str) -> None:
    tree = _run(root, git, ["ls-tree", "-r", "-z", oid])
    if any(
        entry.startswith(b"160000 ") or entry.endswith(b"\t.gitmodules")
        for entry in tree.split(b"\0")
    ):
        raise CatalogError("La rama de destino contiene submódulos no admitidos.")


def _plan(root: Path, git: Path, action: str, name: str, new_name: str) -> tuple:
    if type(action) is not str or action not in _ACTIONS:
        raise CatalogError("Operación de rama inválida.")
    if type(new_name) is not str or (action != "rename" and new_name):
        raise CatalogError("Nombre de destino inválido.")
    _write_checks(root, git)
    keys = _run(
        root, git, ["config", "--local", "--no-includes", "--name-only", "-z", "--list"]
    )
    if any(
        key.startswith(b"branch.") and key.endswith(b".mergeoptions")
        for key in keys.lower().split(b"\0")
    ):
        raise CatalogError("Opciones personalizadas de merge no admitidas.")
    state = _branches(root, git)
    if not state["head"]:
        raise CatalogError("Creá el primer commit antes de administrar ramas.")
    if not state["clean"]:
        raise CatalogError("Guardá tus cambios con un commit antes de continuar.")
    _name(root, git, name)
    head = state["head"]
    current = state["current"]
    branch = next((b for b in state["local"] if b["name"] == name), None)
    if action == "create":
        _new_name(root, git, state, name)
        args = ["branch", "--no-track", "--", name, head]
    else:
        if branch is None:
            raise CatalogError("La rama local ya no existe.")
        target = branch["oid"]
        if action == "rename":
            _new_name(root, git, state, new_name)
            args = ["branch", "-m", "--", name, new_name]
        else:
            if name == current:
                raise CatalogError("Seleccioná una rama distinta de la activa.")
            if action == "switch":
                _check_tree(root, git, target)
                args = ["switch", "--no-guess", "--no-overwrite-ignore", "--", name]
            elif action == "delete":
                if name.casefold() in {"main", "master"}:
                    raise CatalogError("Las ramas main y master están protegidas.")
                if not _ancestor(root, git, target, head):
                    raise CatalogError(
                        "La rama contiene commits no integrados en la rama activa."
                    )
                args = ["branch", "-d", "--", name]
            else:
                if _ancestor(root, git, target, head):
                    raise CatalogError("La rama ya está integrada en la rama activa.")
                if not _ancestor(root, git, head, target):
                    raise CatalogError(
                        "Las ramas divergieron. Merge con conflictos no admitido aún."
                    )
                _check_tree(root, git, target)
                args = [
                    "merge",
                    "--ff-only",
                    "--no-autostash",
                    "--no-overwrite-ignore",
                    target,
                ]
    payload = {
        "action": action,
        "name": name,
        "new_name": new_name,
        "current": current,
        "head": head,
        "target": branch["oid"] if branch else head,
    }
    reviewed = json.dumps([str(root), payload, state], sort_keys=True).encode()
    token = hashlib.sha256(reviewed).hexdigest()
    return {**payload, "token": token}, args


def preview_branch(
    database: Path, repository_id: int, action: str, name: str, new_name: str
) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        preview, _ = _plan(root, git, action, name, new_name)
        return preview


def execute_branch(
    database: Path,
    repository_id: int,
    action: str,
    name: str,
    new_name: str,
    token: str,
) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        preview, args = _plan(root, git, action, name, new_name)
        if type(token) is not str or token != preview["token"]:
            raise CatalogError("Cambió el estado de las ramas. Revisá nuevamente.")
        _recorded_write(database, repository_id, root, git, f"branch_{action}", args)
        return _branches(root, git)
