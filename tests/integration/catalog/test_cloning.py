import subprocess

import pytest

from backend.application.repositories import cloning
from backend.application.repositories.catalog import CatalogError, list_catalog
from backend.infrastructure.git.installation import find_git
from backend.infrastructure.persistence.sqlite.database import (
    database_connection,
    initialize_database,
)

URL = "https://example.org/project.git"


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "catalog.sqlite"
    initialize_database(path)
    return path


def test_clone_registers_pending(database, tmp_path, monkeypatch):
    git = find_git()
    if git is None:
        pytest.skip("Git not installed")
    source = tmp_path / "source"
    source.mkdir()
    subprocess.run([str(git), "init", "-b", "main"], cwd=source, check=True)
    (source / "README.md").write_text("test", encoding="utf-8")
    subprocess.run([str(git), "add", "README.md"], cwd=source, check=True)
    subprocess.run(
        [
            str(git),
            "-c",
            "user.name=Test",
            "-c",
            "user.email=t@example.org",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-m",
            "initial",
        ],
        cwd=source,
        check=True,
    )
    real_clone = cloning._clone
    monkeypatch.setattr(cloning, "_transport_options", lambda: ("file", []))
    monkeypatch.setattr(
        cloning, "_clone", lambda g, _url, dest: real_clone(g, source.as_uri(), dest)
    )
    rid = cloning.clone_repository(database, URL, str(tmp_path), "copy")
    assert (tmp_path / "copy" / "README.md").read_text(encoding="utf-8") == "test"
    row = list_catalog(database)["repositories"][0]
    assert row["id"] == rid and row["trust_status"] == "pending"
    with database_connection(database) as conn:
        operation = conn.execute("SELECT * FROM operations").fetchone()
        assert operation["status"] == "succeeded"
        assert operation["repository_id"] == rid
        assert operation["command"] == "git clone"


def test_clone_rejects_unsafe_inputs(database, tmp_path):
    for url in ("file:///tmp/repo", "https://user:pass@example.org/repo", "--help"):
        with pytest.raises(CatalogError):
            cloning.clone_repository(database, url, str(tmp_path), "copy")
    for name in ("../copy", "CON.txt", "a/b", "foo.", "LPT1"):
        with pytest.raises(CatalogError):
            cloning.clone_repository(database, URL, str(tmp_path), name)
    assert not (tmp_path / "copy").exists()


def test_existing_destination_untouched(database, tmp_path):
    target = tmp_path / "copy"
    target.mkdir()
    marker = target / "keep.txt"
    marker.write_text("keep", encoding="utf-8")
    with pytest.raises(CatalogError, match="ya existe"):
        cloning.clone_repository(database, URL, str(tmp_path), "copy")
    assert marker.read_text(encoding="utf-8") == "keep"


def test_failure_keeps_files_and_does_not_register(database, tmp_path, monkeypatch):
    monkeypatch.setattr(cloning, "find_git", lambda: tmp_path / "git")

    def fail(_git, _url, dest):
        (dest / "partial").touch()
        raise CatalogError("test failure")

    monkeypatch.setattr(cloning, "_clone", fail)
    with pytest.raises(CatalogError, match="test failure"):
        cloning.clone_repository(database, URL, str(tmp_path), "copy")
    assert (tmp_path / "copy" / "partial").exists()
    assert not list_catalog(database)["repositories"]
    with database_connection(database) as conn:
        status = conn.execute("SELECT status FROM operations").fetchone()[0]
        assert status == "indeterminate"
