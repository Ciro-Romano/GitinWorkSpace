"""Use a bare remote in a temporary directory; no real network or credentials."""

import subprocess

import pytest

from backend.application.repositories import synchronization as sync
from backend.application.repositories.catalog import CatalogError, register_repository
from backend.application.repositories.inspection import set_trust
from backend.infrastructure.git.installation import find_git
from backend.infrastructure.persistence.sqlite.database import (
    database_connection,
    initialize_database,
)


@pytest.fixture
def setup(tmp_path, monkeypatch):
    executable = find_git()
    if executable is None:
        pytest.skip("Git not installed")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "no-config"))
    root = tmp_path / "work"
    root.mkdir()
    remote = tmp_path / "remote.git"

    def git(cwd, *args):
        return (
            subprocess.run(
                [str(executable), *args], cwd=cwd, check=True, capture_output=True
            )
            .stdout.decode()
            .strip()
        )

    git(tmp_path, "init", "--bare", "-b", "main", str(remote))
    git(root, "init", "-b", "main")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.invalid")
    (root / "file.txt").write_text("initial", encoding="utf-8")
    git(root, "add", "file.txt")
    git(root, "commit", "-m", "initial")
    git(root, "remote", "add", "origin", str(remote))
    db = tmp_path / "catalog.sqlite"
    initialize_database(db)
    rid = register_repository(db, root)
    set_trust(db, rid, "trusted")
    # Test seam only: production allows HTTPS and never enables file transport.
    monkeypatch.setattr(sync, "_safe_url", lambda value: value == str(remote))
    monkeypatch.setattr(sync, "_transport_options", lambda: ("file", []))
    return db, rid, root, remote, git


def perform(db, rid, action):
    preview = sync.preview_sync(db, rid, "origin", action)
    return sync.synchronize(db, rid, "origin", action, preview["token"])


def test_first_push_and_fetch(setup):
    db, rid, root, remote, git = setup
    assert sync.get_sync_state(db, rid, None)["upstream"] is None
    result = perform(db, rid, "push")
    assert result["upstream"] == {"remote": "origin", "ref": "refs/heads/main"}
    assert git(remote, "rev-parse", "main") == git(root, "rev-parse", "HEAD")
    assert result["ahead"] == result["behind"] == 0
    assert perform(db, rid, "fetch")["last_fetch_at"]
    with database_connection(db) as conn:
        rows = conn.execute("SELECT status FROM operations").fetchall()
        assert [r[0] for r in rows] == ["succeeded", "succeeded"]


def test_fast_forward_pull(setup, tmp_path):
    db, rid, root, remote, git = setup
    perform(db, rid, "push")
    other = tmp_path / "other"
    git(tmp_path, "clone", str(remote), str(other))
    git(other, "config", "user.name", "Test")
    git(other, "config", "user.email", "test@example.invalid")
    (other / "file.txt").write_text("remote update", encoding="utf-8")
    git(other, "add", "file.txt")
    git(other, "commit", "-m", "remote update")
    git(other, "push", "origin", "main")
    assert perform(db, rid, "fetch")["behind"] == 1
    result = perform(db, rid, "pull")
    assert result["behind"] == 0
    assert (root / "file.txt").read_text() == "remote update"
    assert result["last_pull_at"]


def test_dirty_pull_and_stale_preview(setup):
    db, rid, root, _, git = setup
    perform(db, rid, "push")
    preview = sync.preview_sync(db, rid, "origin", "push")
    (root / "file.txt").write_text("local change", encoding="utf-8")
    with pytest.raises(CatalogError):
        sync.preview_sync(db, rid, "origin", "pull")
    git(root, "add", "file.txt")
    git(root, "commit", "-m", "local update")
    with pytest.raises(CatalogError, match="Cambió"):
        sync.synchronize(db, rid, "origin", "push", preview["token"])


def test_restricted_remote_and_trust(setup):
    db, rid, root, _, git = setup
    git(root, "remote", "set-url", "origin", "https://secret@github.com/user/repo")
    state = sync.get_sync_state(db, rid, None)
    assert state["remote"]["url"] is None
    assert not state["can_fetch"]
    set_trust(db, rid, "restricted")
    with pytest.raises(CatalogError):
        sync.get_sync_state(db, rid, None)


def test_url_policy():
    assert sync._safe_url("https://github.com/user/repo.git")
    for value in (
        "http://github.com/user/repo",
        "file:///tmp/repo",
        "ext::x",
        "https://user:secret@github.com/user/repo",
        "https://github.com/x?token=x",
    ):
        assert not sync._safe_url(value)


def test_no_force_push_divergence(setup, tmp_path):
    db, rid, root, remote, git = setup
    perform(db, rid, "push")
    other = tmp_path / "other"
    git(tmp_path, "clone", str(remote), str(other))
    git(other, "config", "user.name", "Test")
    git(other, "config", "user.email", "test@example.invalid")
    (other / "remote.txt").write_text("remote", encoding="utf-8")
    git(other, "add", "remote.txt")
    git(other, "commit", "-m", "remote update")
    git(other, "push", "origin", "main")
    (root / "local.txt").write_text("local", encoding="utf-8")
    git(root, "add", "local.txt")
    git(root, "commit", "-m", "local update")
    original = git(root, "rev-parse", "HEAD")
    with pytest.raises(CatalogError):
        perform(db, rid, "push")
    result = perform(db, rid, "fetch")
    assert result["ahead"] == result["behind"] == 1
    with pytest.raises(CatalogError, match="divergieron"):
        perform(db, rid, "pull")
    assert git(root, "rev-parse", "HEAD") == original
    assert git(remote, "rev-parse", "main") != original


def test_add_origin(setup):
    db, rid, root, remote, git = setup
    with pytest.raises(CatalogError, match="ya existe"):
        sync.add_origin(db, rid, str(remote))
    git(root, "remote", "remove", "origin")
    assert sync.add_origin(db, rid, str(remote))["remote"]["name"] == "origin"
    assert git(root, "remote", "get-url", "origin") == str(remote)
