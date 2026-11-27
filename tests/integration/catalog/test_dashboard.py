import subprocess

import pytest
from test_inspection import repository as repo_fixture  # noqa: F401

from backend.application.repositories.catalog import CatalogError
from backend.application.repositories.dashboard import (
    parse_summary,
    recent_activity,
    repository_summary,
)
from backend.application.repositories.inspection import set_trust
from backend.infrastructure.persistence.sqlite.database import database_connection


def test_summary_unknown_tracking_and_conflicts():
    result = parse_summary(
        b"# branch.oid abc\0# branch.head main\0"
        b"# branch.upstream origin/main\0# branch.ab +2 -3\0"
        b"1 MM N... file\0? new\0u UU N... file2\0"
    )
    assert result == {
        "branch": "main",
        "upstream": "origin/main",
        "ahead": 2,
        "behind": 3,
        "files": 3,
        "conflicts": 1,
    }
    assert parse_summary(b"# branch.head (detached)\0")["ahead"] is None
    assert (
        parse_summary(b"# branch.head main\0# branch.upstream origin/main\0")["behind"]
        is None
    )
    with pytest.raises(CatalogError):
        parse_summary(b"invalid\0")


def test_summary_requires_trust(repo_fixture):  # noqa: F811
    db, rid, _, _ = repo_fixture
    with pytest.raises(CatalogError):
        repository_summary(db, rid)
    set_trust(db, rid, "restricted")
    with pytest.raises(CatalogError):
        repository_summary(db, rid)


def test_summary_real_files_and_tracking(repo_fixture):  # noqa: F811
    db, rid, root, git = repo_fixture
    set_trust(db, rid, "trusted")
    assert repository_summary(db, rid) == {
        "branch": "main",
        "upstream": None,
        "ahead": None,
        "behind": None,
        "files": 0,
        "conflicts": 0,
    }
    git("remote", "add", "origin", "https://example.invalid/repo.git")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    git("branch", "--set-upstream-to=origin/main", "main")
    (root / "tracked.txt").write_text("next")
    git("add", "tracked.txt")
    git("commit", "-m", "next")
    (root / "tracked.txt").write_text("changed again")
    (root / "new.txt").write_text("new")
    result = repository_summary(db, rid)
    assert (result["ahead"], result["behind"], result["files"]) == (1, 0, 2)
    git("update-ref", "-d", "refs/remotes/origin/main")
    assert repository_summary(db, rid)["ahead"] is None


def test_summary_revokes_changed_identity(repo_fixture):  # noqa: F811
    db, rid, root, _ = repo_fixture
    set_trust(db, rid, "trusted")
    (root / ".git").rename(root / ".git-old")
    with pytest.raises(CatalogError):
        repository_summary(db, rid)
    with database_connection(db) as conn:
        assert conn.execute("SELECT trust_status FROM repositories").fetchone()[0] == (
            "pending"
        )


def test_activity_bounded_without_commands(repo_fixture):  # noqa: F811
    db, rid, _, _ = repo_fixture
    assert recent_activity(db) == []
    with database_connection(db) as conn:
        conn.executemany(
            "INSERT INTO operations (repository_id, operation_type, status, "
            "command, message, started_at) VALUES (?, 'commit', 'succeeded', ?, ?, ?)",
            [(rid, "secret", "secret", "2026-01-01T00:00:00+00:00")] * 15,
        )
    rows = recent_activity(db)
    assert len(rows) == 12
    assert [r["id"] for r in rows] == list(range(15, 3, -1))
    assert set(rows[0]) == {
        "id",
        "repository_id",
        "repository_name",
        "operation_type",
        "status",
        "started_at",
    }


def test_summary_real_conflict(repo_fixture):  # noqa: F811
    db, rid, root, git = repo_fixture
    set_trust(db, rid, "trusted")
    git("checkout", "-b", "other")
    (root / "tracked.txt").write_text("other")
    git("add", "tracked.txt")
    git("commit", "-m", "other")
    git("checkout", "main")
    (root / "tracked.txt").write_text("main")
    git("add", "tracked.txt")
    git("commit", "-m", "main")
    with pytest.raises(subprocess.CalledProcessError):
        git("merge", "other")
    summary = repository_summary(db, rid)
    assert summary["conflicts"] == 1
    assert summary["files"] == 1
