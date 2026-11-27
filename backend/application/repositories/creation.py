"""Create a new local Git repository without touching existing folders."""

import os
from datetime import UTC, datetime
from pathlib import Path

from backend.application.repositories.catalog import CatalogError, register_repository
from backend.application.repositories.cloning import _destination
from backend.application.repositories.identity import _valid_email, _valid_name
from backend.application.repositories.inspection import _run
from backend.application.repositories.synchronization import _safe_url
from backend.infrastructure.git.installation import find_git
from backend.infrastructure.persistence.sqlite.database import database_connection

IGNORE_TEMPLATES = {
    "none": "",
    "general": (
        "# Local files\n.env\n.env.*\n!.env.example\n*.log\n.DS_Store\nThumbs.db\n"
    ),
    "python": "# Python\n__pycache__/\n*.py[cod]\n.venv/\nvenv/\n"
    ".pytest_cache/\n.ruff_cache/\n.coverage\nhtmlcov/\nbuild/\ndist/\n*.egg-info/\n",
    "node": "# Node.js\nnode_modules/\ndist/\nbuild/\ncoverage/\n*.tsbuildinfo\n",
    "fullstack": "# Python and Node.js\n__pycache__/\n*.py[cod]\n.venv/\nvenv/\n"
    ".pytest_cache/\n.ruff_cache/\n.coverage\nhtmlcov/\n*.egg-info/\n"
    "node_modules/\ndist/\nbuild/\ncoverage/\n*.tsbuildinfo\n",
}


def create_repository(
    database: Path,
    parent: str,
    name: str,
    readme: bool,
    template: str,
    author: str = "",
    email: str = "",
    origin: str = "",
) -> int:
    if type(readme) is not bool or not isinstance(template, str):
        raise CatalogError("Opciones de creación inválidas.")
    if template not in IGNORE_TEMPLATES:
        raise CatalogError("Plantilla .gitignore no admitida.")
    if not all(isinstance(value, str) for value in (author, email, origin)):
        raise CatalogError("Configuración inicial inválida.")
    if (author or email) and not (_valid_name(author) and _valid_email(email)):
        raise CatalogError(
            "Ingresá un nombre y un correo válidos, o dejá ambos vacíos."
        )
    if origin and not _safe_url(origin):
        raise CatalogError("Usá una URL HTTPS sin credenciales ni parámetros.")
    target = _destination(parent, name)
    if any(os.path.lexists(folder / ".git") for folder in target.parents):
        raise CatalogError("Elegí un destino fuera de otro repositorio Git.")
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
            "started_at) VALUES (?, 'init', 'git init', 'running', ?)",
            (name, datetime.now(UTC).isoformat()),
        ).lastrowid
    rid = None
    outcome = "indeterminate"
    try:
        try:
            target.mkdir()
        except OSError as exc:
            outcome = "rejected"
            raise CatalogError(
                "No se pudo reservar una carpeta nueva de destino."
            ) from exc
        # The isolated runner uses explicit git-dir/work-tree and disables global
        # configuration, external protocols and inherited Git environment variables.
        _run(target, git, ["init", "--template=", "--initial-branch=main"], write=True)
        if readme:
            with (target / "README.md").open(
                "x", encoding="utf-8", newline="\n"
            ) as file:
                file.write(f"# {name}\n")
        if template != "none":
            content = IGNORE_TEMPLATES["general"]
            if template != "general":
                content += "\n" + IGNORE_TEMPLATES[template]
            with (target / ".gitignore").open(
                "x", encoding="utf-8", newline="\n"
            ) as file:
                file.write(content)
        if author:
            for key, value in (("user.name", author.strip()), ("user.email", email)):
                _run(target, git, ["config", "--local", "--", key, value], write=True)
        if origin:
            _run(target, git, ["remote", "add", "origin", origin], write=True)
        rid = register_repository(database, target)
        outcome = "succeeded"
        return rid
    finally:
        # Never delete a partially created folder: the user may have added files.
        with database_connection(database) as connection:
            connection.execute(
                "UPDATE operations SET repository_id = ?, status = ?, "
                "finished_at = ? WHERE id = ?",
                (rid, outcome, datetime.now(UTC).isoformat(), operation),
            )
