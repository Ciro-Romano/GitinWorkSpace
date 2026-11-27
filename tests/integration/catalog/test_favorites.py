from pathlib import Path
from types import SimpleNamespace

import pytest

from backend.application.repositories.catalog import (
    CatalogError,
    list_catalog,
    manage_workspace,
    register_repository,
    set_favorite,
)
from backend.bridge.api import DesktopBridge
from backend.infrastructure.persistence.sqlite.database import initialize_database


@pytest.fixture
def favorite_catalog(tmp_path):
    database = tmp_path / "catalog.sqlite"
    initialize_database(database)
    root = tmp_path / "repo"
    (root / ".git" / "objects").mkdir(parents=True)
    (root / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    rid = register_repository(database, root)
    wid = list_catalog(database)["workspace"]["id"]
    return database, wid, rid, root


def flag(database: Path) -> int:
    return list_catalog(database)["repositories"][0]["is_favorite"]


def test_set_remove_and_persist(favorite_catalog):
    db, wid, rid, root = favorite_catalog
    assert flag(db) == 0
    set_favorite(db, wid, rid, True)
    set_favorite(db, wid, rid, True)
    initialize_database(db)
    assert flag(db) == 1
    assert list_catalog(db)["repositories"][0]["trust_status"] == "pending"
    set_favorite(db, wid, rid, False)
    assert flag(db) == 0
    assert (root / ".git" / "HEAD").read_text().strip() == "ref: refs/heads/main"


def test_workspace_isolation_and_stale_request(favorite_catalog):
    db, wid, rid, _ = favorite_catalog
    set_favorite(db, wid, rid, True)
    manage_workspace(db, "create", name="Personal")
    second = list_catalog(db)["workspace"]["id"]
    with pytest.raises(CatalogError):
        set_favorite(db, wid, rid, False)
    with pytest.raises(CatalogError):
        set_favorite(db, second, rid, True)
    manage_workspace(db, "attach", second, repository_id=rid)
    assert flag(db) == 0
    manage_workspace(db, "switch", wid)
    assert flag(db) == 1


def test_invalid_values_leave_metadata_unchanged(favorite_catalog):
    db, wid, rid, _ = favorite_catalog
    for values in [
        (wid, rid, 1),
        (wid, rid, "true"),
        (True, rid, True),
        (wid, False, True),
        (wid, rid + 999, True),
    ]:
        with pytest.raises(CatalogError):
            set_favorite(db, *values)
    assert flag(db) == 0


def test_bridge_returns_updated_catalog(monkeypatch, favorite_catalog):
    db, wid, rid, _ = favorite_catalog
    monkeypatch.setattr(
        "backend.bridge.api.get_application_paths", lambda: SimpleNamespace(database=db)
    )
    bridge = DesktopBridge()
    result = bridge.set_repository_favorite(wid, rid, True)
    assert result["ok"]
    assert result["data"]["repositories"][0]["is_favorite"] == 1
    assert not bridge.set_repository_favorite(wid, 9999, True)["ok"]
