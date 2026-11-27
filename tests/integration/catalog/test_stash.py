import pytest
from test_inspection import repository  # noqa: F401

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.inspection import inspect_repository, set_trust
from backend.application.repositories.stash import (
    execute_stash,
    list_stashes,
    preview_stash,
)


def perform(db, rid, action, selector="", message=""):
    review = preview_stash(db, rid, action, selector, message)
    return execute_stash(db, rid, action, selector, message, review["token"])


def test_stash_roundtrip(repository):  # noqa: F811
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    (root / "tracked.txt").write_text("staged")
    git("add", "tracked.txt")
    (root / "tracked.txt").write_text("unstaged")
    state = perform(db, rid, "save", message="work")
    assert state["clean"] and len(state["entries"]) == 1
    assert (root / "tracked.txt").read_text() == "initial"
    state = perform(db, rid, "apply", "stash@{0}")
    assert len(state["entries"]) == 1
    assert (root / "tracked.txt").read_text() == "unstaged"
    assert inspect_repository(db, rid)["files"][0]["code"] == "MM"
    state = perform(db, rid, "drop", "stash@{0}")
    assert not state["entries"]
    assert (root / "tracked.txt").read_text() == "unstaged"


def test_untracked_stays(repository):  # noqa: F811
    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    (root / "tracked.txt").write_text("changed")
    (root / "new.txt").write_text("untouched")
    state = perform(db, rid, "save", message="tracked only")
    assert state["untracked_count"] == 1
    assert (root / "new.txt").read_text() == "untouched"
    with pytest.raises(CatalogError):
        preview_stash(db, rid, "apply", "stash@{0}", "")


def test_stale_worktree(repository):  # noqa: F811
    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    (root / "tracked.txt").write_text("first")
    review = preview_stash(db, rid, "save", "", "work")
    (root / "tracked.txt").write_text("second")
    with pytest.raises(CatalogError, match="Cambió"):
        execute_stash(db, rid, "save", "", "work", review["token"])
    assert not list_stashes(db, rid)["entries"]


def test_external_stash_stale_drop(repository):  # noqa: F811
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    (root / "tracked.txt").write_text("first")
    perform(db, rid, "save", message="first")
    review = preview_stash(db, rid, "drop", "stash@{0}", "")
    (root / "tracked.txt").write_text("second")
    git("stash", "push", "-m", "second")
    with pytest.raises(CatalogError, match="Cambió"):
        execute_stash(db, rid, "drop", "stash@{0}", "", review["token"])
    assert len(list_stashes(db, rid)["entries"]) == 2


def test_different_base_and_trust(repository):  # noqa: F811
    db, rid, root, git = repository
    with pytest.raises(CatalogError):
        list_stashes(db, rid)
    set_trust(db, rid, "trusted")
    (root / "tracked.txt").write_text("saved")
    perform(db, rid, "save", message="saved")
    (root / "tracked.txt").write_text("other commit")
    git("commit", "-am", "other")
    with pytest.raises(CatalogError, match="commit base"):
        preview_stash(db, rid, "apply", "stash@{0}", "")
    assert len(list_stashes(db, rid)["entries"]) == 1


def test_ignored_collision(repository):  # noqa: F811
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    (root / ".gitignore").write_text("new.txt\n")
    git("add", ".gitignore")
    git("commit", "-m", "ignore")
    (root / "new.txt").write_text("saved")
    git("add", "-f", "new.txt")
    perform(db, rid, "save", message="saved")
    (root / "new.txt").write_text("ignored local")
    with pytest.raises(CatalogError, match="archivo existente"):
        preview_stash(db, rid, "apply", "stash@{0}", "")
    assert (root / "new.txt").read_text() == "ignored local"


def test_staged_deletion_ignored_replacement(repository):  # noqa: F811
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    (root / ".gitignore").write_text("tracked.txt\n")
    git("add", ".gitignore")
    git("commit", "-m", "ignore")
    git("rm", "tracked.txt")
    (root / "tracked.txt").write_text("replacement")
    with pytest.raises(CatalogError, match="archivo existente"):
        preview_stash(db, rid, "save", "", "work")
    assert (root / "tracked.txt").read_text() == "replacement"
