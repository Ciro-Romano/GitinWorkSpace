import platform
import sqlite3
from pathlib import Path
from threading import Lock

from backend.application.preferences import (
    PreferenceError,
    get_preferences,
    save_last_repository,
    save_preference,
)
from backend.application.repositories.branches import (
    execute_branch,
    list_branches,
    preview_branch,
)
from backend.application.repositories.catalog import (
    CatalogError,
    list_catalog,
    manage_workspace,
    register_repository,
    set_favorite,
)
from backend.application.repositories.cloning import clone_repository
from backend.application.repositories.creation import create_repository
from backend.application.repositories.dashboard import (
    recent_activity,
    repository_summary,
)
from backend.application.repositories.external_tools import open_repository_tool
from backend.application.repositories.identity import get_identity, save_identity
from backend.application.repositories.inspection import (
    inspect_diff,
    inspect_history,
    inspect_repository,
    set_trust,
)
from backend.application.repositories.operations import list_operations
from backend.application.repositories.stash import (
    execute_stash,
    list_stashes,
    preview_stash,
)
from backend.application.repositories.synchronization import (
    add_origin,
    get_sync_state,
    preview_sync,
    synchronize,
)
from backend.application.repositories.tags import execute_tag, list_tags, preview_tag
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

    def get_interface_preferences(self) -> dict:
        try:
            data = get_preferences(get_application_paths().database)
            return {"ok": True, "data": data}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "No se pudieron cargar las preferencias."}

    def save_interface_preference(self, key: str, value: object) -> dict:
        try:
            save_preference(get_application_paths().database, key, value)
            return {"ok": True}
        except PreferenceError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "No se pudo guardar la preferencia."}

    def save_last_repository(self, workspace_id: int, repository_id: int) -> dict:
        try:
            save_last_repository(
                get_application_paths().database, workspace_id, repository_id
            )
            return {"ok": True}
        except PreferenceError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {
                "ok": False,
                "message": "No se pudo guardar el repositorio seleccionado.",
            }

    def open_repository_tool(self, repository_id: int, tool: str) -> dict:
        """Launch an allowlisted desktop application for a trusted worktree."""
        try:
            open_repository_tool(get_application_paths().database, repository_id, tool)
            return {"ok": True}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "No se pudo abrir la herramienta."}

    def get_repository_catalog(self) -> dict:
        """Read only the local application catalog."""
        try:
            return {"ok": True, "data": list_catalog(get_application_paths().database)}
        except CatalogError, OSError, RuntimeError, sqlite3.Error:
            return {"ok": False, "message": "No se pudo consultar el catálogo local."}

    def manage_workspace(
        self,
        action: str,
        workspace_id: int = 0,
        name: str = "",
        repository_id: int = 0,
    ) -> dict:
        if not self._catalog_dialog_lock.acquire(blocking=False):
            return {"ok": False, "message": "Ya hay una operación en curso."}
        try:
            database = get_application_paths().database
            manage_workspace(database, action, workspace_id, name, repository_id)
            return {"ok": True, "data": list_catalog(database)}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error:
            return {"ok": False, "message": "No se pudo actualizar el espacio."}
        finally:
            self._catalog_dialog_lock.release()

    def set_repository_favorite(
        self, workspace_id: int, repository_id: int, favorite: bool
    ) -> dict:
        """Update catalog metadata without invoking Git."""
        if not self._catalog_dialog_lock.acquire(blocking=False):
            return {"ok": False, "message": "Ya hay una operación en curso."}
        try:
            database = get_application_paths().database
            set_favorite(database, workspace_id, repository_id, favorite)
            return {"ok": True, "data": list_catalog(database)}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error:
            return {"ok": False, "message": "No se pudo actualizar el favorito."}
        finally:
            self._catalog_dialog_lock.release()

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

    def choose_clone_parent(self) -> dict:
        import webview

        if not self._catalog_dialog_lock.acquire(blocking=False):
            return {"ok": False, "message": "Ya hay una operación en curso."}
        try:
            if not webview.windows:
                return {"ok": False, "message": "Ventana no disponible."}
            selected = webview.windows[0].create_file_dialog(
                webview.FileDialog.FOLDER, allow_multiple=False
            )
            if not selected:
                return {"ok": True, "cancelled": True}
            return {"ok": True, "path": str(Path(selected[0]).resolve(strict=True))}
        except OSError, RuntimeError, ValueError:
            return {"ok": False, "message": "No se pudo seleccionar la carpeta."}
        finally:
            self._catalog_dialog_lock.release()

    def clone_repository(self, url: str, parent: str, name: str) -> dict:
        if not self._catalog_dialog_lock.acquire(blocking=False):
            return {"ok": False, "message": "Ya hay una operación en curso."}
        try:
            database = get_application_paths().database
            rid = clone_repository(database, url, parent, name)
            return {"ok": True, "repository_id": rid, "data": list_catalog(database)}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {
                "ok": False,
                "message": "Resultado no confirmado. Revisá la carpeta.",
            }
        finally:
            self._catalog_dialog_lock.release()

    def create_repository(
        self,
        parent: str,
        name: str,
        readme: bool,
        template: str,
        author: str,
        email: str,
        origin: str,
    ) -> dict:
        if not self._catalog_dialog_lock.acquire(blocking=False):
            return {"ok": False, "message": "Ya hay una operación en curso."}
        try:
            database = get_application_paths().database
            rid = create_repository(
                database, parent, name, readme, template, author, email, origin
            )
            return {"ok": True, "repository_id": rid, "data": list_catalog(database)}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {
                "ok": False,
                "message": "Resultado no confirmado. Revisá la carpeta.",
            }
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

    def get_operations(
        self, status: str = "", query: str = "", before: int = 0, limit: int = 50
    ) -> dict:
        """Expose only bounded operation metadata, never raw commands or output."""
        try:
            data = list_operations(
                get_application_paths().database, status, query, before, limit
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error:
            return {"ok": False, "message": "No se pudo consultar el historial."}

    def get_dashboard_summary(self, repository_id: int) -> dict:
        try:
            data = repository_summary(get_application_paths().database, repository_id)
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "No se pudo consultar el estado."}

    def get_dashboard_activity(self) -> dict:
        try:
            data = recent_activity(get_application_paths().database)
            return {"ok": True, "data": data}
        except OSError, RuntimeError, sqlite3.Error:
            return {"ok": False, "message": "No se pudo consultar la actividad."}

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

    def get_repository_history(
        self, repository_id: int, scope: str = "head", limit: int = 50
    ) -> dict:
        """Return a bounded history for an authorized repository."""
        try:
            data = inspect_history(
                get_application_paths().database, repository_id, scope, limit
            )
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

    def get_sync_state(self, repository_id: int, remote: str | None) -> dict:
        try:
            data = get_sync_state(
                get_application_paths().database, repository_id, remote
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, UnicodeError:
            return {"ok": False, "message": "No se pudo consultar la sincronización."}

    def preview_sync(self, repository_id: int, remote: str, action: str) -> dict:
        try:
            data = preview_sync(
                get_application_paths().database, repository_id, remote, action
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, UnicodeError:
            return {"ok": False, "message": "No se pudo preparar la sincronización."}

    def synchronize_repository(
        self, repository_id: int, remote: str, action: str, token: str
    ) -> dict:
        try:
            data = synchronize(
                get_application_paths().database, repository_id, remote, action, token
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, UnicodeError:
            return {
                "ok": False,
                "message": "Resultado no confirmado. Actualizá y revisá el remoto.",
            }

    def add_origin(self, repository_id: int, url: str) -> dict:
        try:
            data = add_origin(get_application_paths().database, repository_id, url)
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, UnicodeError:
            return {
                "ok": False,
                "message": "No se pudo confirmar el registro de origin.",
            }

    def get_repository_identity(self, repository_id: int) -> dict:
        try:
            return {
                "ok": True,
                "data": get_identity(get_application_paths().database, repository_id),
            }
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, UnicodeError:
            return {"ok": False, "message": "No se pudo consultar la identidad Git."}

    def save_repository_identity(
        self, repository_id: int, name: str, email: str
    ) -> dict:
        try:
            data = save_identity(
                get_application_paths().database, repository_id, name, email
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, UnicodeError:
            return {"ok": False, "message": "Guardado no confirmado. Recargá."}

    def get_repository_branches(self, repository_id: int) -> dict:
        try:
            data = list_branches(get_application_paths().database, repository_id)
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "No se pudieron consultar las ramas."}

    def preview_branch_operation(
        self, repository_id: int, action: str, name: str, new_name: str
    ) -> dict:
        try:
            data = preview_branch(
                get_application_paths().database, repository_id, action, name, new_name
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "No se pudo revisar la operación."}

    def execute_branch_operation(
        self, repository_id: int, action: str, name: str, new_name: str, token: str
    ) -> dict:
        try:
            data = execute_branch(
                get_application_paths().database,
                repository_id,
                action,
                name,
                new_name,
                token,
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "Resultado no confirmado. Actualizá."}

    def get_repository_tags(self, repository_id: int) -> dict:
        try:
            data = list_tags(get_application_paths().database, repository_id)
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "No se pudieron consultar las etiquetas."}

    def preview_tag_operation(
        self, repository_id: int, action: str, name: str, remote: str, commit: str
    ) -> dict:
        try:
            data = preview_tag(
                get_application_paths().database,
                repository_id,
                action,
                name,
                remote,
                commit,
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "No se pudo revisar la etiqueta."}

    def execute_tag_operation(
        self,
        repository_id: int,
        action: str,
        name: str,
        remote: str,
        commit: str,
        token: str,
    ) -> dict:
        try:
            data = execute_tag(
                get_application_paths().database,
                repository_id,
                action,
                name,
                remote,
                commit,
                token,
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "Resultado no confirmado. Actualizá."}

    def get_repository_stashes(self, repository_id: int) -> dict:
        try:
            data = list_stashes(get_application_paths().database, repository_id)
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "No se pudo consultar stash."}

    def preview_stash_operation(
        self, repository_id: int, action: str, selector: str, message: str
    ) -> dict:
        try:
            data = preview_stash(
                get_application_paths().database,
                repository_id,
                action,
                selector,
                message,
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "No se pudo revisar stash."}

    def execute_stash_operation(
        self, repository_id: int, action: str, selector: str, message: str, token: str
    ) -> dict:
        try:
            data = execute_stash(
                get_application_paths().database,
                repository_id,
                action,
                selector,
                message,
                token,
            )
            return {"ok": True, "data": data}
        except CatalogError as exc:
            return {"ok": False, "message": str(exc)}
        except OSError, RuntimeError, sqlite3.Error, ValueError:
            return {"ok": False, "message": "Resultado no confirmado. Actualizá."}
