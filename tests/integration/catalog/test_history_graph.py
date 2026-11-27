# ruff: noqa: F811

import pytest
from test_inspection import repository  # noqa: F401

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.inspection import inspect_history, set_trust


def test_graph_divergence_merge_and_refs(repository):
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    git("switch", "-c", "feature")
    (root / "feature.txt").write_text("feature", encoding="utf-8")
    git("add", "feature.txt")
    git("commit", "-m", "feature commit")
    git("tag", "-a", "v1", "-m", "Version 1")
    git("switch", "main")
    (root / "tracked.txt").write_text("main", encoding="utf-8")
    git("commit", "-am", "main commit")
    git("update-ref", "refs/remotes/origin/feature", "feature")
    before = inspect_history(db, rid, "head")
    assert [c["subject"] for c in before["commits"]] == ["main commit", "initial"]
    all_commits = inspect_history(db, rid, "all")["commits"]
    assert len(all_commits) == 3
    feature = next(c for c in all_commits if c["subject"] == "feature commit")
    assert {tuple(r.values()) for r in feature["refs"]} == {
        ("feature", "local"),
        ("origin/feature", "remote"),
        ("v1", "tag"),
    }
    git("merge", "--no-ff", "feature", "-m", "merge feature")
    result = inspect_history(db, rid, "all")
    commits = result["commits"]
    assert result["head"] == commits[0]["hash"]
    assert len(commits[0]["parents"]) == 2
    order = {c["hash"]: i for i, c in enumerate(commits)}
    for c in commits:
        assert all(order[p] > order[c["hash"]] for p in c["parents"])
    assert commits[-1]["parents"] == []


def test_graph_scope_and_limit_validation(repository):
    db, rid, _, _ = repository
    set_trust(db, rid, "trusted")
    for scope, limit in (("invalid", 50), ("all", True), ("all", 201)):
        with pytest.raises(CatalogError):
            inspect_history(db, rid, scope, limit)


def test_graph_truncation_and_stash_exclusion(repository):
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    for i in range(51):
        git("commit", "--allow-empty", "-m", f"Commit {i}")
    (root / "tracked.txt").write_text("stash", encoding="utf-8")
    git("stash", "push", "-m", "Temporary work")
    result = inspect_history(db, rid, "all", 50)
    assert len(result["commits"]) == 50 and result["has_more"]
    assert result["commits"][-1]["parents"][0] not in {
        c["hash"] for c in result["commits"]
    }
    expanded = inspect_history(db, rid, "all", 100)
    assert len(expanded["commits"]) == 52 and not expanded["has_more"]
    assert all("Temporary work" not in c["subject"] for c in expanded["commits"])


def test_graph_unborn_and_detached(repository):
    db, rid, _, git = repository
    set_trust(db, rid, "trusted")
    git("switch", "--orphan", "empty")
    result = inspect_history(db, rid, "head")
    assert result["head"] is None and result["commits"] == []
    result = inspect_history(db, rid, "all")
    assert result["head"] is None and len(result["commits"]) == 1
    git("switch", "--detach", "main")
    result = inspect_history(db, rid, "all")
    assert result["head"] == result["commits"][0]["hash"]
