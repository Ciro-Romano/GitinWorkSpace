
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class ApplicationPaths:
    """Centralized application paths."""

    root: Path
    data: Path
    backups: Path
    logs: Path
    cache: Path
    database: Path


def get_application_paths(
    root: Path | None = None,
) -> ApplicationPaths:
    """Resolve application storage paths."""

    if root is None:
        local_app_data = os.environ.get("LOCALAPPDATA")

        if not local_app_data:
            raise RuntimeError("LOCALAPPDATA is not available.")

        root = Path(local_app_data) / "GitinWorkSpace"

    root = root.resolve()

    return ApplicationPaths(
        root=root,
        data=root / "data",
        backups=root / "backups",
        logs=root / "logs",
        cache=root / "cache",
        database=root / "data" / "gitin_workspace.sqlite",
    )


def initialize_application_paths(
    root: Path | None = None,
) -> ApplicationPaths:
    """Create application storage directories."""

    paths = get_application_paths(root)

    for directory in (
        paths.root,
        paths.data,
        paths.backups,
        paths.logs,
        paths.cache,
    ):
        directory.mkdir(parents=True, exist_ok=True)

    return paths
