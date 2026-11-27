"""Clone a conventional HTTPS repository into a new folder, pending trust."""

import os
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile

from backend.application.repositories.catalog import CatalogError, register_repository
from backend.application.repositories.synchronization import (
    _safe_url,
    _transport_options,
)
from backend.infrastructure.git.installation import find_git
from backend.infrastructure.persistence.sqlite.database import database_connection


def _destination(parent: str, name: str) -> Path:
    if (
        not isinstance(name, str)
        or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_. -]{0,99}", name)
        or name.endswith((".", " "))
    ):
        raise CatalogError("Nombre de carpeta inválido.")
    if name.split(".")[0].upper().rstrip() in {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        *(f"COM{i}" for i in range(10)),
        *(f"LPT{i}" for i in range(10)),
    }:
        raise CatalogError("Nombre de carpeta reservado.")
    try:
        folder = Path(parent)
        if not folder.is_absolute():
            raise CatalogError("Seleccioná una carpeta absoluta.")
        folder = folder.resolve(strict=True)
        if not folder.is_dir():
            raise CatalogError("Seleccioná una carpeta existente.")
        target = folder / name
        # Refuse any existing entry, including broken symlinks.
        if os.path.lexists(target):
            raise CatalogError("La carpeta de destino ya existe. Elegí otro nombre.")
    except (OSError, RuntimeError, TypeError) as exc:
        raise CatalogError("No se pudo acceder a la carpeta de destino.") from exc
    return target


def _clone(git: Path, url: str, target: Path) -> None:
    protocol, options = _transport_options()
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
    try:
        with TemporaryDirectory(prefix="gitin-clone-") as cwd, TemporaryFile() as error:
            hooks = Path(cwd) / "hooks"
            hooks.mkdir()
            cmd = [
                str(git),
                "--no-pager",
                *options,
                "-c",
                f"core.hooksPath={hooks}",
                "-c",
                "core.fsmonitor=false",
                "-c",
                "core.symlinks=false",
                "-c",
                "gc.auto=0",
                "-c",
                "maintenance.auto=false",
                "clone",
                "--template=",
                "--no-recurse-submodules",
                "--no-local",
                "--",
                url,
                str(target),
            ]
            result = subprocess.run(
                cmd,
                cwd=cwd,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=error,
                timeout=300,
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
                        "Autenticación no disponible. Revisá Git Credential Manager."
                    )
                raise CatalogError(
                    "Git no confirmó la clonación. Revisá la URL y la conexión."
                )
    except subprocess.TimeoutExpired as exc:
        raise CatalogError(
            "Clonación excedió el tiempo límite. Revisá la carpeta."
        ) from exc
    except OSError as exc:
        raise CatalogError("No se pudo ejecutar Git. Revisá la carpeta.") from exc


def clone_repository(database: Path, url: str, parent: str, name: str) -> int:
    if not isinstance(url, str) or not _safe_url(url):
        raise CatalogError("Usá una URL HTTPS de Git, sin credenciales ni parámetros.")
    target = _destination(parent, name)
    git = find_git()
    if git is None:
        raise CatalogError("Git no está instalado o no fue detectado.")
    with database_connection(database) as connection:
        existing = connection.execute(
            "SELECT id FROM repositories WHERE normalized_path = ?",
            (os.path.normcase(str(target)),),
        ).fetchone()
        if existing:
            raise CatalogError("El destino ya está registrado en el catálogo.")
        operation = connection.execute(
            "INSERT INTO operations (repository_name, operation_type, command, status, "
            "started_at) VALUES (?, 'clone', 'git clone', 'running', ?)",
            (name, datetime.now(UTC).isoformat()),
        ).lastrowid
    rid = None
    outcome = "indeterminate"
    try:
        # Exclusive reservation: never operate on a pre-existing folder.
        try:
            target.mkdir()
        except OSError as exc:
            outcome = "rejected"
            raise CatalogError(
                "No se pudo reservar una carpeta nueva de destino."
            ) from exc
        _clone(git, url, target)
        rid = register_repository(database, target)
        outcome = "succeeded"
        return rid
    finally:
        # Do not remove any files on failure: the destination may contain work.
        with database_connection(database) as connection:
            connection.execute(
                "UPDATE operations SET repository_id = ?, status = ?, "
                "finished_at = ? WHERE id = ?",
                (rid, outcome, datetime.now(UTC).isoformat(), operation),
            )
