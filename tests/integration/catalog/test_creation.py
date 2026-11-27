import pytest

from backend.application.repositories import creation
from backend.application.repositories.catalog import CatalogError, list_catalog
from backend.application.repositories.identity import get_identity
from backend.application.repositories.inspection import inspect_repository, set_trust
from backend.infrastructure.git.installation import find_git
from backend.infrastructure.persistence.sqlite.database import (
    database_connection,
    initialize_database,
)


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "catalog.sqlite"
    initialize_database(path)
    return path


def test_create_repository_with_options(database, tmp_path):
    if find_git() is None:
        pytest.skip("Git not installed")
    rid = creation.create_repository(
        database,
        str(tmp_path),
        "New Project",
        True,
        "fullstack",
        "Test Author",
        "test@example.org",
        "https://example.org/project.git",
    )
    root = tmp_path / "New Project"
    assert (root / ".git" / "HEAD").read_text().strip() == "ref: refs/heads/main"
    assert (root / "README.md").read_text() == "# New Project\n"
    ignore = (root / ".gitignore").read_text()
    assert all(value in ignore for value in (".env\n", ".venv/", "node_modules/"))
    assert list_catalog(database)["repositories"][0]["trust_status"] == "pending"
    set_trust(database, rid, "trusted")
    assert get_identity(database, rid) == {
        "name": "Test Author",
        "email": "test@example.org",
        "ready": True,
    }
    status = inspect_repository(database, rid)
    assert status["branch"] == "main"
    assert {f["path"] for f in status["files"]} == {"README.md", ".gitignore"}
    config = (root / ".git" / "config").read_text()
    assert "https://example.org/project.git" in config
    with database_connection(database) as conn:
        op = conn.execute(
            "SELECT * FROM operations WHERE operation_type='init'"
        ).fetchone()
        assert op["status"] == "succeeded" and op["repository_id"] == rid


def test_create_empty(database, tmp_path):
    if find_git() is None:
        pytest.skip("Git not installed")
    rid = creation.create_repository(database, str(tmp_path), "empty", False, "none")
    assert rid > 0
    assert {p.name for p in (tmp_path / "empty").iterdir()} == {".git"}
    set_trust(database, rid, "trusted")
    assert inspect_repository(database, rid)["clean"]
    assert not get_identity(database, rid)["ready"]


@pytest.mark.parametrize(
    "options",
    [
        ("../escape", True, "general", "", "", ""),
        ("NUL.txt", True, "general", "", "", ""),
        ("project", True, "unknown", "", "", ""),
        ("project", True, "general", "Author", "", ""),
        ("project", True, "general", "Author", "bad", ""),
        ("project", True, "general", "", "", "https://a:b@example.org/repo"),
        ("project", "yes", "general", "", "", ""),
    ],
)
def test_create_rejects_invalid_options(database, tmp_path, options):
    with pytest.raises(CatalogError):
        creation.create_repository(database, str(tmp_path), *options)
    assert not (tmp_path / "project").exists()
    assert not list_catalog(database)["repositories"]


def test_existing_and_nested_folders_untouched(database, tmp_path):
    root = tmp_path / "existing"
    root.mkdir()
    marker = root / "keep.txt"
    marker.write_text("keep")
    with pytest.raises(CatalogError, match="ya existe"):
        creation.create_repository(database, str(tmp_path), "existing", True, "general")
    assert marker.read_text() == "keep"
    (root / ".git").mkdir()
    with pytest.raises(CatalogError, match="fuera de otro"):
        creation.create_repository(database, str(root), "nested", True, "general")
    assert not (root / "nested").exists()


def test_failed_initialization_keeps_folder(database, tmp_path, monkeypatch):
    monkeypatch.setattr(creation, "find_git", lambda: tmp_path / "git")

    def fail(root, *_args, **_kwargs):
        (root / "partial").touch()
        raise CatalogError("failure")

    monkeypatch.setattr(creation, "_run", fail)
    with pytest.raises(CatalogError, match="failure"):
        creation.create_repository(database, str(tmp_path), "partial", True, "general")
    assert (tmp_path / "partial" / "partial").exists()
    assert not list_catalog(database)["repositories"]
    with database_connection(database) as conn:
        status = conn.execute("SELECT status FROM operations").fetchone()[0]
        assert status == "indeterminate"
