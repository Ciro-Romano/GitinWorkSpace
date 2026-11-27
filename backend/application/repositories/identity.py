"""Read and configure the local Git commit identity of a trusted repository."""

import re
from datetime import UTC, datetime
from pathlib import Path

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.inspection import _run, _trusted_query
from backend.infrastructure.persistence.sqlite.database import database_connection


def _valid_name(value: object) -> bool:
    return (
        isinstance(value, str)
        and 0 < len(value.strip()) <= 200
        and not any(ord(char) < 32 or char in "<>\x7f" for char in value)
    )


def _valid_email(value: object) -> bool:
    return (
        isinstance(value, str)
        and len(value) <= 254
        and re.fullmatch(r"[^\s<>@\x00-\x1f\x7f]+@[^\s<>@\x00-\x1f\x7f]+", value)
        is not None
    )


def _read_identity(root: Path, git: Path) -> dict:
    raw = _run(root, git, ["config", "--local", "--no-includes", "--null", "--list"])
    values: dict[str, list[str]] = {"user.name": [], "user.email": []}
    for entry in raw.decode("utf-8", "strict").split("\0"):
        key, _, value = entry.partition("\n")
        if key.lower() in values:
            values[key.lower()].append(value)
    names, emails = values["user.name"], values["user.email"]
    name = names[-1] if names else ""
    email = emails[-1] if emails else ""
    return {
        "name": name,
        "email": email,
        "ready": (
            len(names) == len(emails) == 1 and _valid_name(name) and _valid_email(email)
        ),
    }


def get_identity(database: Path, repository_id: int) -> dict:
    with _trusted_query(database, repository_id) as (root, git):
        return _read_identity(root, git)


def save_identity(database: Path, repository_id: int, name: str, email: str) -> dict:
    if not _valid_name(name) or not _valid_email(email):
        raise CatalogError("Ingresá un nombre y un correo válidos.")
    name = name.strip()
    with _trusted_query(database, repository_id) as (root, git):
        with database_connection(database) as connection:
            operation_id = connection.execute(
                "INSERT INTO operations (repository_id, repository_name, "
                "operation_type, command, status, started_at) "
                "VALUES (?, ?, 'identity', 'git config --local', 'running', ?)",
                (repository_id, root.name, datetime.now(UTC).isoformat()),
            ).lastrowid
        outcome = "indeterminate"
        try:
            for key, value in (("user.name", name), ("user.email", email)):
                _run(
                    root,
                    git,
                    ["config", "--local", "--replace-all", "--", key, value],
                    write=True,
                )
            result = _read_identity(root, git)
            if result != {"name": name, "email": email, "ready": True}:
                raise CatalogError("No se pudo verificar la identidad guardada.")
            outcome = "succeeded"
            return result
        except (CatalogError, UnicodeError) as exc:
            raise CatalogError(
                "Guardado no confirmado. Recargá la identidad; puede haber "
                "cambios parciales."
            ) from exc
        finally:
            with database_connection(database) as connection:
                connection.execute(
                    "UPDATE operations SET status = ?, finished_at = ? WHERE id = ?",
                    (outcome, datetime.now(UTC).isoformat(), operation_id),
                )
