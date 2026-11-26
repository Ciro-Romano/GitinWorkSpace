from pathlib import Path

import pytest

from backend.application.repositories.catalog import (
    CatalogError,
    list_catalog,
    register_repository,
)
from backend.infrastructure.persistence.sqlite.database import initialize_database


@pytest.fixture
def database(tmp_path):
    db = tmp_path / "catalog.sqlite"
    initialize_database(db)
    return db


def candidate(root: Path) -> Path:
    marker = root / ".git"
    (marker / "objects").mkdir(parents=True)
    (marker / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    return root


def test_empty(database):
    assert list_catalog(database)["repositories"] == []


def test_register_and_reopen(database, tmp_path):
    root = candidate(tmp_path / "repo con espacios")
    rid = register_repository(database, root)
    data = list_catalog(database)
    assert data["workspace"]["name"] == "General"
    assert data["repositories"][0]["id"] == rid
    assert data["repositories"][0]["trust_status"] == "pending"
    assert data["repositories"][0]["path"] == str(root.resolve())


def test_duplicate(database, tmp_path):
    root = candidate(tmp_path / "repo")
    assert register_repository(database, root) == register_repository(database, root)
    assert len(list_catalog(database)["repositories"]) == 1


def test_reject_non_repository(database, tmp_path):
    with pytest.raises(CatalogError):
        register_repository(database, tmp_path)
    assert list_catalog(database)["repositories"] == []


def test_reject_gitfile(database, tmp_path):
    (tmp_path / ".git").write_text("gitdir: elsewhere", encoding="utf-8")
    with pytest.raises(CatalogError):
        register_repository(database, tmp_path)


def test_multiple(database, tmp_path):
    for name in ("first", "second"):
        register_repository(database, candidate(tmp_path / name))
    assert [r["name"] for r in list_catalog(database)["repositories"]] == [
        "first",
        "second",
    ]
