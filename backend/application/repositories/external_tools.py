"""Open an authorized worktree in fixed Windows desktop tools."""

import os
import subprocess
from pathlib import Path

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.concurrency import repository_gate
from backend.application.repositories.inspection import _identity, _invalidate, _row
from backend.infrastructure.persistence.sqlite.database import database_connection

EDITOR_NAMES = ("vscode", "vscode_insiders", "vscodium")
TOOL_NAMES = (*EDITOR_NAMES, "terminal", "explorer")


def _windows_candidates(tool: str) -> list[Path]:
    if os.name != "nt":
        raise CatalogError("Esta integración está disponible en Windows.")
    if tool in EDITOR_NAMES:
        folder, filename = {
            "vscode": ("Microsoft VS Code", "Code.exe"),
            "vscode_insiders": ("Microsoft VS Code Insiders", "Code - Insiders.exe"),
            "vscodium": ("VSCodium", "VSCodium.exe"),
        }[tool]
        candidates = []
        for variable in ("LOCALAPPDATA", "ProgramFiles", "ProgramFiles(x86)"):
            base = Path(os.environ.get(variable, ""))
            if base.is_absolute():
                if variable == "LOCALAPPDATA":
                    base = base / "Programs"
                candidates.append(base / folder / filename)
        return candidates
    system = Path(os.environ.get("SystemRoot", ""))
    if not system.is_absolute():
        return []
    return [
        system / "System32" / "cmd.exe"
        if tool == "terminal"
        else system / "explorer.exe"
    ]


def _find_tool(tool: str, root: Path) -> Path:
    for candidate in _windows_candidates(tool):
        try:
            executable = candidate.resolve(strict=True)
            if (
                executable.is_absolute()
                and executable.is_file()
                and executable.suffix.lower() == ".exe"
                and not executable.is_relative_to(root)
            ):
                return executable
        except OSError, RuntimeError:
            continue
    raise CatalogError("No se encontró la herramienta en su instalación habitual.")


def open_repository_tool(database: Path, repository_id: int, tool: str) -> None:
    """Only fixed tools, no supplied command, executable, path or shell expression."""
    if not isinstance(tool, str) or tool not in TOOL_NAMES:
        raise CatalogError("Herramienta no admitida.")
    with database_connection(database) as connection:
        root = Path(_row(connection, repository_id)["path"])
        with repository_gate.reserve(root):
            row = _row(connection, repository_id)
            if row["trust_status"] != "trusted":
                raise CatalogError(
                    "Autorizá el repositorio antes de abrir herramientas."
                )
            try:
                valid = _identity(root) == row["trust_identity"]
            except CatalogError:
                valid = False
            if not valid:
                _invalidate(connection, repository_id)
                raise CatalogError("Cambió el repositorio. Autorizalo nuevamente.")
            executable = _find_tool(tool, root)
            if tool == "terminal":
                if str(root).startswith("\\\\"):
                    raise CatalogError("CMD no admite esta carpeta de red como inicio.")
                args = [str(executable), "/d"]
                cwd = root
                flags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
            else:
                args = [str(executable), str(root)]
                cwd = executable.parent
                flags = 0
            try:
                subprocess.Popen(
                    args,
                    cwd=cwd,
                    shell=False,
                    close_fds=True,
                    creationflags=flags,
                )
            except OSError as exc:
                raise CatalogError(
                    "No se pudo iniciar la herramienta externa."
                ) from exc
