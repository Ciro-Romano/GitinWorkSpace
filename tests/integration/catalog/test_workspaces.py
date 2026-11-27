from pathlib import Path

import pytest

from backend.application.repositories.catalog import (
    CatalogError,
    list_catalog,
    manage_workspace,
    register_repository,
)
from backend.application.repositories.dashboard import recent_activity
from backend.infrastructure.persistence.sqlite.database import (
    database_connection,
    initialize_database,
)


@pytest.fixture
def db(tmp_path):
    database = tmp_path / "workspaces.sqlite"
    initialize_database(database)
    return database


def make_repo(root: Path) -> Path:
    (root / ".git" / "objects").mkdir(parents=True)
    (root / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    return root


def create(db, name="Trabajo"):
    manage_workspace(db, "create", name=name)
    return list_catalog(db)["workspace"]["id"]


def test_create_switch_persistence_and_rename(db):
    general = list_catalog(db)["workspace"]["id"]
    wid = create(db, "  Trabajo  ")
    assert list_catalog(db)["workspace"] == {"id": wid, "name": "Trabajo"}
    manage_workspace(db, "rename", wid, "Laboral")
    initialize_database(db)
    assert list_catalog(db)["workspace"]["name"] == "Laboral"
    manage_workspace(db, "switch", general)
    assert list_catalog(db)["workspace"]["id"] == general
    assert len(list_catalog(db)["workspaces"]) == 2


def test_names_and_general_protected(db):
    general = list_catalog(db)["workspace"]["id"]
    wid = create(db)
    for name in (" trabajo ", "GENERAL", "", "bad\nname", "x" * 61):
        with pytest.raises(CatalogError):
            create(db, name)
    for action in ("rename", "delete"):
        with pytest.raises(CatalogError):
            manage_workspace(db, action, general, "Other")
    with pytest.raises(CatalogError):
        manage_workspace(db, "switch", 999)
    assert list_catalog(db)["workspace"]["id"] == wid


def test_memberships_without_duplication(db, tmp_path):
    general = list_catalog(db)["workspace"]["id"]
    root = make_repo(tmp_path / "repo")
    rid = register_repository(db, root)
    wid = create(db)
    data = list_catalog(db)
    assert not data["repositories"]
    assert data["available_repositories"][0]["id"] == rid
    manage_workspace(db, "attach", wid, repository_id=rid)
    assert register_repository(db, root) == rid
    assert len(list_catalog(db)["repositories"]) == 1
    with database_connection(db) as conn:
        assert conn.execute("SELECT COUNT(*) FROM repositories").fetchone()[0] == 1
        count = conn.execute("SELECT COUNT(*) FROM workspace_repositories").fetchone()[
            0
        ]
        assert count == 2
    manage_workspace(db, "detach", general, repository_id=rid)
    with pytest.raises(CatalogError):
        manage_workspace(db, "detach", wid, repository_id=rid)
    assert root.is_dir()
    assert len(list_catalog(db)["repositories"]) == 1


def test_register_active_and_delete_only_empty(db, tmp_path):
    general = list_catalog(db)["workspace"]["id"]
    wid = create(db)
    rid = register_repository(db, make_repo(tmp_path / "repo"))
    with pytest.raises(CatalogError):
        manage_workspace(db, "delete", wid)
    manage_workspace(db, "attach", general, repository_id=rid)
    manage_workspace(db, "detach", wid, repository_id=rid)
    manage_workspace(db, "delete", wid)
    assert list_catalog(db)["workspace"]["id"] == general
    assert list_catalog(db)["repositories"][0]["id"] == rid
    assert len(list_catalog(db)["workspaces"]) == 1


def test_activity_is_workspace_scoped(db, tmp_path):
    first = register_repository(db, make_repo(tmp_path / "first"))
    create(db)
    second = register_repository(db, make_repo(tmp_path / "second"))
    with database_connection(db) as conn:
        conn.executemany(
            "INSERT INTO operations "
            "(repository_id, operation_type, status, started_at) "
            "VALUES (?, 'commit', 'succeeded', '2026-01-01T00:00:00+00:00')",
            [(first,), (second,)],
        )
    assert [r["repository_id"] for r in recent_activity(db)] == [second]


def test_invalid_preference_falls_back(db):
    general = list_catalog(db)["workspace"]["id"]
    create(db)
    with database_connection(db) as conn:
        conn.execute(
            "UPDATE preferences SET value='9999' WHERE key='workspace.active_id'"
        )
    assert list_catalog(db)["workspace"]["id"] == general
