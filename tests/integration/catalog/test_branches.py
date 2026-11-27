import pytest
from test_inspection import repository  # noqa: F401

from backend.application.repositories.branches import (
    execute_branch,
    list_branches,
    preview_branch,
)
from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.inspection import set_trust
from backend.infrastructure.persistence.sqlite.database import database_connection


def _do(db, rid, action, name, new_name=""):
    review = preview_branch(db, rid, action, name, new_name)
    return execute_branch(db, rid, action, name, new_name, review["token"])


def test_branch_lifecycle(repository):  # noqa: F811
    db, rid, _, _ = repository
    set_trust(db, rid, "trusted")
    assert list_branches(db, rid)["current"] == "main"
    result = _do(db, rid, "create", "feature/test")
    assert {b["name"] for b in result["local"]} == {"main", "feature/test"}
    assert _do(db, rid, "switch", "feature/test")["current"] == "feature/test"
    result = _do(db, rid, "rename", "feature/test", "feature/new")
    assert result["current"] == "feature/new"
    _do(db, rid, "switch", "main")
    assert len(_do(db, rid, "delete", "feature/new")["local"]) == 1
    with database_connection(db) as conn:
        count = conn.execute(
            "SELECT count(*) FROM operations WHERE status='succeeded'"
        ).fetchone()[0]
        assert count == 5


def test_merge_fast_forward(repository):  # noqa: F811
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    _do(db, rid, "create", "feature")
    _do(db, rid, "switch", "feature")
    (root / "tracked.txt").write_text("new")
    git("add", "tracked.txt")
    git("commit", "-m", "feature")
    _do(db, rid, "switch", "main")
    with pytest.raises(CatalogError, match="no integrados"):
        preview_branch(db, rid, "delete", "feature", "")
    result = _do(db, rid, "merge", "feature")
    assert (root / "tracked.txt").read_text() == "new"
    assert result["current"] == "main"
    assert len({b["oid"] for b in result["local"]}) == 1


def test_dirty_and_stale_blocked(repository):  # noqa: F811
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    _do(db, rid, "create", "feature")
    review = preview_branch(db, rid, "switch", "feature", "")
    (root / "untracked.txt").write_text("keep")
    with pytest.raises(CatalogError, match="cambios"):
        execute_branch(db, rid, "switch", "feature", "", review["token"])
    assert (root / "untracked.txt").read_text() == "keep"
    (root / "untracked.txt").unlink()
    git("branch", "new-ref")
    with pytest.raises(CatalogError, match="Cambió"):
        execute_branch(db, rid, "switch", "feature", "", review["token"])
    assert list_branches(db, rid)["current"] == "main"


def test_divergent_merge_rejected(repository):  # noqa: F811
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    git("branch", "feature")
    git("switch", "feature")
    (root / "tracked.txt").write_text("feature")
    git("commit", "-am", "feature")
    git("switch", "main")
    (root / "tracked.txt").write_text("main")
    git("commit", "-am", "main")
    with pytest.raises(CatalogError, match="divergieron"):
        preview_branch(db, rid, "merge", "feature", "")
    assert (root / "tracked.txt").read_text() == "main"
    assert not (root / ".git" / "MERGE_HEAD").exists()


def test_ref_validation_and_protection(repository):  # noqa: F811
    db, rid, _, _ = repository
    set_trust(db, rid, "trusted")
    for name in ("--force", "../bad", "HEAD", "main", "MAIN", "main/child"):
        with pytest.raises(CatalogError):
            preview_branch(db, rid, "create", name, "")
    _do(db, rid, "create", "feature")
    _do(db, rid, "switch", "feature")
    with pytest.raises(CatalogError, match="protegidas"):
        preview_branch(db, rid, "delete", "main", "")
    with pytest.raises(CatalogError):
        preview_branch(db, rid, "delete", "feature", "")


def test_remote_refs_and_trust(repository):  # noqa: F811
    db, rid, _, git = repository
    with pytest.raises(CatalogError):
        list_branches(db, rid)
    set_trust(db, rid, "trusted")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
    assert [r["name"] for r in list_branches(db, rid)["remote"]] == ["origin/main"]


def test_ignored_files_preserved(repository):  # noqa: F811
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    git("branch", "feature")
    git("switch", "feature")
    (root / "ignored.txt").write_text("tracked on feature")
    git("add", "ignored.txt")
    git("commit", "-m", "track file")
    git("switch", "main")
    (root / ".git" / "info" / "exclude").write_text("ignored.txt\n")
    (root / "ignored.txt").write_text("local data")
    review = preview_branch(db, rid, "switch", "feature", "")
    with pytest.raises(CatalogError):
        execute_branch(db, rid, "switch", "feature", "", review["token"])
    assert (root / "ignored.txt").read_text() == "local data"
    assert list_branches(db, rid)["current"] == "main"
