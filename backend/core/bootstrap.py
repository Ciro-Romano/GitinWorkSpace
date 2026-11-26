
from backend.core.paths import (
    ApplicationPaths,
    initialize_application_paths,
)


def bootstrap() -> ApplicationPaths:
    """Initialize application infrastructure."""

    paths = initialize_application_paths()

    return paths
