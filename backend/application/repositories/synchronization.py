"""Explicit, confirmed synchronization for conventional HTTPS remotes."""

import hashlib
import json
import os
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryFile
from urllib.parse import urlsplit

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.inspection import _run, _status, _trusted_query
from backend.application.repositories.writes import _recorded_write, _write_checks
from backend.infrastructure.persistence.sqlite.database import database_connection

_ACTIONS = {"fetch", "pull", "push"}
_REMOTE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}\Z")


def _safe_url(url: str) -> bool:
    # Deliberately narrow: no credentials, query, fragments or helper syntax.
    try:
        parts = urlsplit(url)
        return bool(
            parts.scheme == "https"
            and parts.hostname
            and re.fullmatch(r"[A-Za-z0-9.-]+", parts.hostname)
            and parts.netloc == parts.hostname
            and re.fullmatch(r"/[A-Za-z0-9._/-]+", parts.path)
            and not any(p in (".", "..") for p in parts.path.split("/"))
            and not parts.query
            and not parts.fragment
            and url == f"https://{parts.hostname}{parts.path}"
            and len(url) <= 2048
        )
    except ValueError:
        return False


def _config(root: Path, git: Path, key: str) -> list[str]:
    raw = _run(root, git, ["config", "--local", "--no-includes", "-z", "--list"])
    result = []
    for record in raw.decode("utf-8", "strict").split("\0"):
        name, _, value = record.partition("\n")
        if name == key:
            result.append(value)
    return result


def _remotes(root: Path, git: Path) -> list[dict]:
    result = []
    for name in _run(root, git, ["remote"]).decode("utf-8", "strict").splitlines():
        if not _REMOTE_NAME.fullmatch(name) or name in ("HEAD", ".", ".."):
            continue
        urls = _config(root, git, f"remote.{name}.url")
        pushurls = _config(root, git, f"remote.{name}.pushurl")
        mapping = f"+refs/heads/*:refs/remotes/{name}/*"
        fetchspec = _config(root, git, f"remote.{name}.fetch")
        supported = (
            len(urls) == 1
            and _safe_url(urls[0])
            and (not pushurls or pushurls == urls)
            and fetchspec == [mapping]
        )
        result.append(
            {
                "name": name,
                "url": urls[0] if len(urls) == 1 and _safe_url(urls[0]) else None,
                "supported": supported,
            }
        )
    return result


def _oid(root: Path, git: Path, ref: str) -> str | None:
    try:
        raw = _run(root, git, ["rev-parse", "--verify", f"{ref}^{{commit}}"])
    except CatalogError:
        return None
    value = raw.decode("ascii").strip()
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value):
        raise CatalogError("Identificador Git no reconocido.")
    return value


def _state(root: Path, git: Path, remote: str | None = None) -> dict:
    if remote is not None and (
        not isinstance(remote, str) or not _REMOTE_NAME.fullmatch(remote)
    ):
        raise CatalogError("Remoto inválido.")
    remotes = _remotes(root, git)
    selected = next((r for r in remotes if r["name"] == remote), None)
    if remote is None:
        selected = next((r for r in remotes if r["name"] == "origin"), None)
        selected = selected or (remotes[0] if remotes else None)
    branch = _run(root, git, ["symbolic-ref", "--quiet", "HEAD"]).decode().strip()
    if not branch.startswith("refs/heads/"):
        raise CatalogError("Seleccioná una rama local antes de sincronizar.")
    short = branch.removeprefix("refs/heads/")
    head = _oid(root, git, "HEAD")
    clean = _status(root, git)["clean"]
    upstream_remote = _config(root, git, f"branch.{short}.remote")
    upstream_merge = _config(root, git, f"branch.{short}.merge")
    upstream = None
    if upstream_remote or upstream_merge:
        if (
            len(upstream_remote) != 1
            or len(upstream_merge) != 1
            or not upstream_merge[0].startswith("refs/heads/")
        ):
            raise CatalogError("Configuración de upstream no admitida.")
        upstream = {"remote": upstream_remote[0], "ref": upstream_merge[0]}
    target = None
    tracking = None
    ahead = behind = None
    compatible = False
    if selected and selected["supported"]:
        name = selected["name"]
        compatible = upstream is None or upstream["remote"] == name
        if compatible:
            target = upstream["ref"] if upstream else branch
            _run(root, git, ["check-ref-format", target])
            tracking = _oid(root, git, f"refs/remotes/{name}/{target[11:]}")
            if head and tracking:
                counts = _run(
                    root,
                    git,
                    ["rev-list", "--left-right", "--count", f"{head}...{tracking}"],
                ).split()
                ahead, behind = map(int, counts)
    return {
        "remotes": remotes,
        "remote": selected,
        "branch": short,
        "head": head,
        "clean": clean,
        "upstream": upstream,
        "target": target,
        "tracking": tracking,
        "ahead": ahead,
        "behind": behind,
        "can_fetch": bool(selected and selected["supported"]),
        "can_pull": bool(compatible and upstream and clean and head),
        "can_push": bool(compatible and head and (behind is None or behind == 0)),
    }


def _with_metadata(database: Path, repository_id: int, state: dict) -> dict:
    with database_connection(database) as conn:
        row = conn.execute(
            "SELECT last_fetch_at, last_pull_at, last_push_at FROM repository_metadata "
            "WHERE repository_id = ?",
            (repository_id,),
        ).fetchone()
    return {
        **state,
        "last_fetch_at": row[0] if row else None,
        "last_pull_at": row[1] if row else None,
        "last_push_at": row[2] if row else None,
    }


def get_sync_state(database: Path, repository_id: int, remote: str | None) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        return _with_metadata(database, repository_id, _state(root, git, remote))


def _preview(state: dict, action: str) -> dict:
    if (
        not isinstance(action, str)
        or action not in _ACTIONS
        or not state[f"can_{action}"]
    ):
        raise CatalogError("Operación no disponible para el estado actual.")
    payload = {k: state[k] for k in ("remote", "branch", "head", "upstream", "target")}
    payload["action"] = action
    payload["tracking"] = state["tracking"]
    payload["clean"] = state["clean"]
    token = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    return {**payload, "token": token}


def preview_sync(database: Path, repository_id: int, remote: str, action: str) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        _sync_checks(root, git)
        return _preview(_state(root, git, remote), action)


def _sync_checks(root: Path, git: Path) -> None:
    _write_checks(root, git)
    raw = _run(
        root,
        git,
        ["config", "--local", "--no-includes", "--name-only", "-z", "--list"],
    )
    for key in raw.decode("utf-8", "strict").lower().split("\0"):
        if key.startswith("branch.") and key.endswith(".mergeoptions"):
            raise CatalogError("Opciones personalizadas de merge no admitidas.")
        if key.startswith("push.") and key not in {
            "push.default",
            "push.autosetupremote",
            "push.followtags",
            "push.gpgsign",
        }:
            raise CatalogError("Configuración de Push no admitida en esta versión.")


def _transport_options() -> tuple[str, list[str]]:
    options = [
        "-c",
        "http.sslVerify=true",
        "-c",
        "http.followRedirects=false",
        "-c",
        "credential.helper=",
    ]
    if os.name == "nt":
        options += ["-c", "credential.helper=manager"]
    return "https", options


def _network(root: Path, git: Path, args: list[str]) -> None:
    protocol, options = _transport_options()
    # GCM may need the OS profile to access the Windows credential store.
    allowed = {
        "SYSTEMROOT",
        "WINDIR",
        "TEMP",
        "TMP",
        "TMPDIR",
        "HOME",
        "USERPROFILE",
        "APPDATA",
        "LOCALAPPDATA",
        "HOMEDRIVE",
        "HOMEPATH",
    }
    env = {k: v for k, v in os.environ.items() if k.upper() in allowed}
    env.update(
        {
            "PATH": str(git.parent),
            "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
            "GCM_INTERACTIVE": "never",
            "GIT_ALLOW_PROTOCOL": protocol,
            "GIT_PROTOCOL_FROM_USER": "0",
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_NO_REPLACE_OBJECTS": "1",
        }
    )
    cmd = [
        str(git),
        "--no-pager",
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
        *options,
        *args,
    ]
    try:
        with TemporaryFile() as error:
            result = subprocess.run(
                cmd,
                cwd=root,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=error,
                timeout=120,
                check=False,
                shell=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if result.returncode:
                error.seek(0)
                detail = error.read(65536).lower()
                if any(
                    x in detail
                    for x in (
                        b"authentication",
                        b"credential",
                        b"403",
                        b"401",
                        b"username",
                    )
                ):
                    raise CatalogError(
                        "Autenticación rechazada o no disponible. "
                        "Revisá Git Credential Manager."
                    )
                if any(
                    x in detail
                    for x in (b"non-fast-forward", b"fetch first", b"rejected")
                ):
                    raise CatalogError(
                        "El remoto rechazó la operación. "
                        "Ejecutá Fetch y revisá las ramas."
                    )
                raise CatalogError(
                    "Git no confirmó la sincronización. "
                    "Revisá la conexión y ejecutá Fetch."
                )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise CatalogError(
            "Sincronización interrumpida o sin resultado confirmado."
        ) from exc


def _record_success(database: Path, repository_id: int, action: str) -> None:
    column = {"fetch": "last_fetch_at", "pull": "last_pull_at", "push": "last_push_at"}[
        action
    ]
    with database_connection(database) as conn:
        conn.execute(
            f"INSERT INTO repository_metadata (repository_id, {column}) VALUES (?, ?) "
            f"ON CONFLICT(repository_id) DO UPDATE SET {column} = excluded.{column}",
            (repository_id, datetime.now(UTC).isoformat()),
        )


def synchronize(
    database: Path, repository_id: int, remote: str, action: str, token: str
) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        _sync_checks(root, git)
        state = _state(root, git, remote)
        preview = _preview(state, action)
        if token != preview["token"]:
            raise CatalogError(
                "Cambió el estado o destino. Revisá la operación nuevamente."
            )
        # Use an exact allowed remote and explicit refs. Never force a push.
        name = state["remote"]["name"]
        prefix = f"refs/remotes/{name}/"
        symrefs = (
            _run(root, git, ["for-each-ref", "--format=%(symref)", prefix])
            .decode("utf-8", "strict")
            .splitlines()
        )
        if any(ref and not ref.startswith(prefix) for ref in symrefs):
            raise CatalogError("Referencias remotas simbólicas no admitidas.")
        start = datetime.now(UTC).isoformat()
        with database_connection(database) as conn:
            op = conn.execute(
                "INSERT INTO operations "
                "(repository_id, repository_name, operation_type, "
                "command, status, started_at) VALUES (?, ?, ?, ?, 'running', ?)",
                (repository_id, root.name, action, f"git {action}", start),
            ).lastrowid
        outcome = "indeterminate"
        try:
            if action in ("fetch", "pull"):
                refspec = f"+refs/heads/*:refs/remotes/{name}/*"
                if action == "pull":
                    target = state["target"]
                    refspec = f"+{target}:refs/remotes/{name}/{target[11:]}"
                _network(
                    root,
                    git,
                    [
                        "fetch",
                        "--no-tags",
                        "--no-prune",
                        "--no-recurse-submodules",
                        "--no-auto-maintenance",
                        "--refmap=",
                        "--",
                        name,
                        refspec,
                    ],
                )
                _record_success(database, repository_id, "fetch")
                if action == "pull":
                    fresh = _state(root, git, name)
                    if (
                        not fresh["can_pull"]
                        or fresh["head"] != state["head"]
                        or fresh["branch"] != state["branch"]
                        or fresh["upstream"] != state["upstream"]
                        or fresh["remote"] != state["remote"]
                        or not fresh["tracking"]
                    ):
                        raise CatalogError(
                            "Fetch completado; Pull cancelado por cambios de estado."
                        )
                    _sync_checks(root, git)
                    if fresh["ahead"] and fresh["behind"]:
                        raise CatalogError(
                            "Fetch completado; las ramas divergieron. "
                            "Pull no realizado."
                        )
                    incoming = _run(
                        root, git, ["ls-tree", "-r", "-z", fresh["tracking"]]
                    )
                    if any(
                        entry.startswith(b"160000 ") or entry.endswith(b"\t.gitmodules")
                        for entry in incoming.split(b"\0")
                    ):
                        raise CatalogError("Fetch completado; submódulos no admitidos.")
                    _run(
                        root,
                        git,
                        [
                            "merge",
                            "--ff-only",
                            "--no-autostash",
                            "--no-overwrite-ignore",
                            fresh["tracking"],
                        ],
                        write=True,
                    )
            else:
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
                ]
                if state["upstream"] is None:
                    args.append("--set-upstream")
                args.extend(["--", name, f"{state['head']}:{state['target']}"])
                # A symbolic source is required to establish an upstream.
                if state["upstream"] is None:
                    args[-1] = f"refs/heads/{state['branch']}:{state['target']}"
                _network(root, git, args)
            _record_success(database, repository_id, action)
            result = _with_metadata(database, repository_id, _state(root, git, name))
            outcome = "succeeded"
            return result
        finally:
            with database_connection(database) as conn:
                conn.execute(
                    "UPDATE operations SET status = ?, finished_at = ? WHERE id = ?",
                    (outcome, datetime.now(UTC).isoformat(), op),
                )


def add_origin(database: Path, repository_id: int, url: str) -> dict:
    if not isinstance(url, str) or not _safe_url(url):
        raise CatalogError("Ingresá una URL HTTPS válida sin credenciales.")
    with _trusted_query(database, repository_id) as (root, git):
        _sync_checks(root, git)
        if "origin" in _run(root, git, ["remote"]).decode().splitlines():
            raise CatalogError("origin ya existe. No se reemplaza automáticamente.")
        _recorded_write(
            database,
            repository_id,
            root,
            git,
            "remote_add",
            ["remote", "add", "origin", url],
        )
        return _with_metadata(database, repository_id, _state(root, git, "origin"))
