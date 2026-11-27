import pytest
from test_inspection import repository  # noqa: F401
from test_synchronization import setup  # noqa: F401

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.inspection import set_trust
from backend.application.repositories.tags import execute_tag, list_tags, preview_tag


def perform(db, rid, action, name="", remote="", commit=""):
    review = preview_tag(db, rid, action, name, remote, commit)
    return execute_tag(db, rid, action, name, remote, commit, review["token"])


def test_tag_lifecycle(repository):  # noqa: F811
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    original = list_tags(db, rid)["head"]
    (root / "tracked.txt").write_text("uncommitted")
    state = perform(db, rid, "create", "v0.1.0")
    assert state["tags"][0]["name"] == "v0.1.0"
    assert state["tags"][0]["commit"] == state["head"]
    assert (root / "tracked.txt").read_text() == "uncommitted"
    assert not perform(db, rid, "delete", "v0.1.0")["tags"]
    assert list_tags(db, rid)["head"] == original


def test_duplicate_invalid_and_untrusted(repository):  # noqa: F811
    db, rid, _, _ = repository
    with pytest.raises(CatalogError):
        list_tags(db, rid)
    set_trust(db, rid, "trusted")
    perform(db, rid, "create", "v1")
    for name in ("v1", "V1", "v1/child", "--force", "../bad", "HEAD"):
        with pytest.raises(CatalogError):
            preview_tag(db, rid, "create", name, "", "")


def test_stale_preview(repository):  # noqa: F811
    db, rid, _, git = repository
    set_trust(db, rid, "trusted")
    review = preview_tag(db, rid, "create", "v1", "", "")
    git("tag", "other")
    with pytest.raises(CatalogError, match="Cambió"):
        execute_tag(db, rid, "create", "v1", "", "", review["token"])
    assert [t["name"] for t in list_tags(db, rid)["tags"]] == ["other"]


def test_annotated_and_historical_commit(repository):  # noqa: F811
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    old = list_tags(db, rid)["head"]
    (root / "tracked.txt").write_text("second")
    git("commit", "-am", "second")
    git("tag", "-a", "annotated", "-m", "release")
    state = perform(db, rid, "create", "old", commit=old)
    tags = {t["name"]: t for t in state["tags"]}
    assert tags["annotated"]["kind"] == "tag"
    assert tags["annotated"]["commit"] == state["head"]
    assert tags["old"]["commit"] == old


def test_publish_and_fetch_tags(setup):  # noqa: F811
    db, rid, root, remote, git = setup
    state = perform(db, rid, "create", "v1")
    oid = state["head"]
    perform(db, rid, "publish", "v1", "origin")
    assert git(remote, "rev-parse", "refs/tags/v1") == oid
    perform(db, rid, "delete", "v1")
    assert git(remote, "rev-parse", "refs/tags/v1") == oid
    state = perform(db, rid, "fetch", remote="origin")
    assert state["tags"][0]["oid"] == oid


def test_remote_tag_conflict_not_overwritten(setup):  # noqa: F811
    db, rid, root, remote, git = setup
    perform(db, rid, "create", "v1")
    perform(db, rid, "publish", "v1", "origin")
    original = git(remote, "rev-parse", "refs/tags/v1")
    perform(db, rid, "delete", "v1")
    (root / "file.txt").write_text("second")
    git(root, "commit", "-am", "second")
    state = perform(db, rid, "create", "v1")
    local = state["head"]
    with pytest.raises(CatalogError):
        perform(db, rid, "publish", "v1", "origin")
    with pytest.raises(CatalogError):
        perform(db, rid, "fetch", remote="origin")
    assert git(remote, "rev-parse", "refs/tags/v1") == original
    assert git(root, "rev-parse", "refs/tags/v1") == local
