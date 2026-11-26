import platform
import sqlite3
from pathlib import Path
from threading import Lock

from backend.application.repositories.catalog import (
    CatalogError,
    list_catalog,
    register_repository,
)
from backend.application.repositories.inspection import (
    inspect_diff,
    inspect_history,
    inspect_repository,
    set_trust,
)
from backend.application.repositories.writes import (
    change_index,
    create_commit,
    preview_commit,
)
from backend.core.paths import get_application_paths
from backend.core.version import APP_NAME, APP_VERSION
from backend.infrastructure.git.installation import GitInfo, detect_git


class DesktopBridge:
    """Public desktop application API."""

    def get_app_info(self) -> dict[str, str]:
        """Return application and runtime information."""
        return {
            "name": APP_NAME,
            "version": APP_VERSION,
            "platform": platform.system(),
            "python_version": platform.python_version(),
        }

    def get_git_info(self) -> GitInfo:
        """Return the result of the fixed Git installation probe."""
        return detect_git()

    def __init__(self) -> None:
        self._catalog_dialog_lock = Lock()

    def get_repository_catalog(self) -> dict:
        """Read only the local application catalog."""
        try:
            return {"ok": True, "data": list_catalog(get_application_paths().database)}
        except CatalogError, OSError, RuntimeError, sqlite3.Error:
            return {"ok": False, "message": "No se pudo consultar el catálogo local."}

    def add_repository(self) -> dict:
        """Select a folder and register it without invoking Git."""
        import webview

        if not self._catalog_dialog_lock.acquire(blocking=False):
            return {"ok": False, "message": "Ya hay una selección en curso."}
        try:
            if not webview.windows:
                return {"ok": False, "message": "Ventana no disponible."}
            selected = webview.windows[0].create_file_dialog(
                webview.FileDialog.FOLDER, allow_multiple=False
            )
            if not selected:
                return {"ok": True, "cancelled": True}
            database = get_application_paths().database
            rid = register_repository(database, Path(selected[0]))
            return {"ok": True, "repository_id": rid, "data": list_catalog(database)}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error:
            return {"ok": False, "message": "No se pudo registrar el repositorio."}
        finally:
            self._catalog_dialog_lock.release()

    def set_repository_trust(self, repository_id: int, decision: str) -> dict:
        """Persist an explicit trust decision."""
        try:
            database = get_application_paths().database
            set_trust(database, repository_id, decision)
            return {"ok": True, "data": list_catalog(database)}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error:
            return {"ok": False, "message": "No se pudo actualizar la confianza."}

    def get_repository_status(self, repository_id: int) -> dict:
        """Read branch and file status only for trusted repositories."""
        try:
            database = get_application_paths().database
            return {"ok": True, "data": inspect_repository(database, repository_id)}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error:
            return {"ok": False, "message": "No se pudo consultar el repositorio."}

    def get_repository_diff(self, repository_id: int, path: str, area: str) -> dict:
        """Return a tracked-file diff for an authorized repository."""
        try:
            data = inspect_diff(
                get_application_paths().database, repository_id, path, area
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error:
            return {"ok": False, "message": "No se pudo consultar la diferencia."}

    def get_repository_history(self, repository_id: int) -> dict:
        """Return a bounded history for an authorized repository."""
        try:
            data = inspect_history(get_application_paths().database, repository_id)
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error:
            return {"ok": False, "message": "No se pudo consultar el historial."}

    def get_commit_preview(self, repository_id: int) -> dict:
        try:
            data = preview_commit(get_application_paths().database, repository_id)
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, UnicodeError:
            return {"ok": False, "message": "No se pudo preparar la confirmación."}

    def change_repository_index(
        self, repository_id: int, path: str, action: str
    ) -> dict:
        try:
            data = change_index(
                get_application_paths().database, repository_id, path, action
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, UnicodeError:
            return {
                "ok": False,
                "message": "Resultado no confirmado. Actualizá el estado.",
            }

    def commit_repository(self, repository_id: int, message: str, token: str) -> dict:
        try:
            data = create_commit(
                get_application_paths().database, repository_id, message, token
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, UnicodeError:
            return {
                "ok": False,
                "message": "Resultado no confirmado. Actualizá el estado.",
            }
