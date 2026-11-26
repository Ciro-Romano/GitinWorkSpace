from backend.core.paths import (
    ApplicationPaths,
    initialize_application_paths,
)
from backend.infrastructure.persistence.sqlite.database import (
    initialize_database,
)


def bootstrap() -> ApplicationPaths:
    """Initialize application infrastructure."""

    paths = initialize_application_paths()

    initialize_database(paths.database)

    return paths
