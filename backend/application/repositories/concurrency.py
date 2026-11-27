"""Process-local exclusion for independent conventional Git worktrees."""

import os
from contextlib import contextmanager
from pathlib import Path
from threading import Lock

from backend.application.repositories.catalog import CatalogError

MAX_CONCURRENT_REPOSITORIES = 3


class RepositoryGate:
    """Reserve both the path and Git directory identity atomically.

    Never wait for a busy repository, or occupy a slot while waiting. External
    Git processes remain subject to Git's own locks and the review tokens.
    """

    def __init__(self, limit: int = MAX_CONCURRENT_REPOSITORIES) -> None:
        self._limit = limit
        self._mutex = Lock()
        self._resources: set[tuple] = set()
        self._active = 0

    @contextmanager
    def reserve(self, root: Path):
        keys = {("path", os.path.normcase(str(root)))}
        try:
            marker = (root / ".git").stat()
            if marker.st_ino:
                keys.add(("git", marker.st_dev, marker.st_ino))
        except OSError:
            # Identity validation in the caller handles missing/invalid markers.
            pass
        with self._mutex:
            if keys & self._resources:
                raise CatalogError("Hay una operación en curso en este repositorio.")
            if self._active >= self._limit:
                raise CatalogError(
                    "Límite de tareas Git simultáneas alcanzado. Intentá nuevamente."
                )
            self._resources.update(keys)
            self._active += 1
        try:
            yield
        finally:
            with self._mutex:
                self._resources.difference_update(keys)
                self._active -= 1


repository_gate = RepositoryGate()
