
from backend.core.paths import (
    get_application_paths,
    initialize_application_paths,
)


def test_application_paths(tmp_path):
    paths = get_application_paths(tmp_path)

    assert paths.root == tmp_path.resolve()
    assert paths.data == paths.root / "data"
    assert paths.backups == paths.root / "backups"
    assert paths.logs == paths.root / "logs"
    assert paths.cache == paths.root / "cache"


def test_database_path(tmp_path):
    paths = get_application_paths(tmp_path)

    assert paths.database.name == "gitin_workspace.sqlite"
    assert paths.database.parent == paths.data


def test_initialize_directories(tmp_path):
    paths = initialize_application_paths(tmp_path)

    assert paths.data.is_dir()
    assert paths.backups.is_dir()
    assert paths.logs.is_dir()
    assert paths.cache.is_dir()


def test_initialization_is_idempotent(tmp_path):
    first = initialize_application_paths(tmp_path)
    second = initialize_application_paths(tmp_path)

    assert first == second


def test_paths_without_initialization(tmp_path):
    paths = get_application_paths(tmp_path / "application")

    assert not paths.root.exists()
    assert not paths.database.exists()
