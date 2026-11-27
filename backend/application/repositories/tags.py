"""Reviewed Git tag operations; never force or delete remote references."""

import hashlib
import json
import re
from datetime import UTC, datetime
from pathlib import Path

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.inspection import _run, _trusted_query
from backend.application.repositories.synchronization import (
    _network,
    _remotes,
    _sync_checks,
)
from backend.application.repositories.writes import _recorded_write, _write_checks
from backend.infrastructure.persistence.sqlite.database import database_connection

_HASH = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
_NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./-]{0,199}\Z")
_ACTIONS = {"create", "delete", "publish", "fetch"}


def _state(root: Path, git: Path) -> dict:
    raw = _run(
        root,
        git,
        [
            "for-each-ref",
            "--sort=-creatordate",
            "--format=%(refname)%00%(objectname)%00%(objecttype)"
            "%00%(*objectname)%00%(*objecttype)%00%(symref)",
            "refs/tags/",
        ],
    )
    tags = []
    for line in raw.decode("utf-8", "strict").splitlines():
        ref, oid, kind, peeled, peeled_kind, symbolic = line.split("\0")
        if symbolic or not _HASH.fullmatch(oid) or not ref.startswith("refs/tags/"):
            raise CatalogError("Referencia de etiqueta no admitida.")
        tags.append(
            {
                "name": ref[10:],
                "oid": oid,
                "kind": kind,
                "commit": (
                    oid
                    if kind == "commit"
                    else peeled
                    if peeled_kind == "commit"
                    else None
                ),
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
    return {"head": head, "tags": tags, "remotes": _remotes(root, git)}


def list_tags(database: Path, repository_id: int) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        return _state(root, git)


def _plan(
    root: Path, git: Path, action: str, name: str, remote: str, commit: str
) -> tuple:
    if type(action) is not str or action not in _ACTIONS:
        raise CatalogError("Operación de etiqueta inválida.")
    if any(type(value) is not str for value in (name, remote, commit)):
        raise CatalogError("Parámetros inválidos.")
    if (action != "create" and commit) or (
        action not in {"fetch", "publish"} and remote
    ):
        raise CatalogError("Parámetros incompatibles con la operación.")
    _write_checks(root, git)
    state = _state(root, git)
    target = None
    destination = None
    if action != "fetch":
        if not _NAME.fullmatch(name) or name.upper() == "HEAD":
            raise CatalogError("Nombre de etiqueta inválido.")
        ref = f"refs/tags/{name}"
        _run(root, git, ["check-ref-format", ref])
        tag = next((t for t in state["tags"] if t["name"] == name), None)
        if action == "create":
            candidate = name.casefold()
            if any(
                candidate == t["name"].casefold()
                or candidate.startswith(t["name"].casefold() + "/")
                or t["name"].casefold().startswith(candidate + "/")
                for t in state["tags"]
            ):
                raise CatalogError("La etiqueta ya existe o se superpone con otra.")
            target = commit or state["head"]
            if not target or not _HASH.fullmatch(target):
                raise CatalogError(
                    "Seleccioná un commit válido mediante su hash completo."
                )
            verified = (
                _run(root, git, ["rev-parse", "--verify", f"{target}^{{commit}}"])
                .decode()
                .strip()
            )
            if verified != target:
                raise CatalogError("El destino debe ser un commit exacto.")
            args = ["update-ref", "--no-deref", ref, target, "0" * len(target)]
        elif tag is None:
            raise CatalogError("La etiqueta local ya no existe.")
        else:
            target = tag["oid"]
            args = ["update-ref", "--no-deref", "-d", ref, target]
    elif name:
        raise CatalogError("Fetch de etiquetas no acepta un nombre.")
    if action in {"fetch", "publish"}:
        _sync_checks(root, git)
        destination = next(
            (r for r in state["remotes"] if r["name"] == remote and r["supported"]),
            None,
        )
        if destination is None:
            raise CatalogError("Seleccioná un remoto HTTPS admitido.")
        if action == "publish":
            args = [
                "-c",
                "push.followTags=false",
                "-c",
                "push.gpgSign=false",
                "-c",
                "push.autoSetupRemote=false",
                "push",
                "--porcelain",
                "--no-follow-tags",
                "--recurse-submodules=no",
                "--",
                remote,
                f"{target}:refs/tags/{name}",
            ]
        else:
            args = [
                "fetch",
                "--atomic",
                "--no-tags",
                "--no-prune",
                "--no-prune-tags",
                "--no-recurse-submodules",
                "--no-auto-maintenance",
                "--refmap=",
                "--",
                remote,
                "refs/tags/*:refs/tags/*",
            ]
    payload = {
        "action": action,
        "name": name,
        "remote": destination,
        "commit": commit,
        "target": target,
    }
    reviewed = json.dumps([str(root), payload, state], sort_keys=True).encode()
    token = hashlib.sha256(reviewed).hexdigest()
    return {**payload, "token": token}, args


def preview_tag(
    database: Path, repository_id: int, action: str, name: str, remote: str, commit: str
) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        return _plan(root, git, action, name, remote, commit)[0]


def execute_tag(
    database: Path,
    repository_id: int,
    action: str,
    name: str,
    remote: str,
    commit: str,
    token: str,
) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        preview, args = _plan(root, git, action, name, remote, commit)
        if type(token) is not str or token != preview["token"]:
            raise CatalogError("Cambió el estado de las etiquetas. Revisá nuevamente.")
        if action in {"create", "delete"}:
            _recorded_write(database, repository_id, root, git, f"tag_{action}", args)
        else:
            with database_connection(database) as conn:
                op = conn.execute(
                    "INSERT INTO operations "
                    "(repository_id, repository_name, operation_type, "
                    "command, status, started_at) VALUES (?, ?, ?, ?, 'running', ?)",
                    (
                        repository_id,
                        root.name,
                        f"tag_{action}",
                        "git push (tag)" if action == "publish" else "git fetch (tags)",
                        datetime.now(UTC).isoformat(),
                    ),
                ).lastrowid
            outcome = "indeterminate"
            try:
                _network(root, git, args)
                outcome = "succeeded"
            finally:
                with database_connection(database) as conn:
                    conn.execute(
                        "UPDATE operations SET status=?, finished_at=? WHERE id=?",
                        (outcome, datetime.now(UTC).isoformat(), op),
                    )
        return _state(root, git)
