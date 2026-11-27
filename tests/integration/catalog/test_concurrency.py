# ruff: noqa: F811

import shutil
from concurrent.futures import ThreadPoolExecutor
from threading import Event

import pytest
from test_inspection import repository  # noqa: F401

from backend.application.repositories.catalog import CatalogError, register_repository
from backend.application.repositories.concurrency import RepositoryGate
from backend.application.repositories.inspection import (
    _trusted_query,
    inspect_repository,
    set_trust,
)
from backend.application.repositories.writes import change_index


def test_independent_git_operation_while_first_repo_busy(repository):
    database, rid, root, _ = repository
    other = root.parent / "other"
    shutil.copytree(root, other)
    other_id = register_repository(database, other)
    set_trust(database, rid, "trusted")
    set_trust(database, other_id, "trusted")
    (other / "tracked.txt").write_text("new", encoding="utf-8")
    entered = Event()
    release = Event()

    def hold_query():
        with _trusted_query(database, rid):
            entered.set()
            assert release.wait(15)

    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(hold_query)
        try:
            assert entered.wait(10)
            second = executor.submit(
                change_index, database, other_id, "tracked.txt", "stage"
            )
            assert second.result(timeout=10)["files"][0]["code"] == "M "
            assert not first.done()
            with pytest.raises(CatalogError, match="operación en curso"):
                inspect_repository(database, rid)
            with pytest.raises(CatalogError, match="operación en curso"):
                set_trust(database, rid, "restricted")
        finally:
            release.set()
        first.result(timeout=10)
    assert inspect_repository(database, rid)["clean"]
    set_trust(database, rid, "restricted")
    with pytest.raises(CatalogError, match="Autorizá"):
        inspect_repository(database, rid)


def test_capacity_and_release(tmp_path):
    gate = RepositoryGate(limit=3)
    roots = [tmp_path / str(index) for index in range(4)]
    with gate.reserve(roots[0]), gate.reserve(roots[1]), gate.reserve(roots[2]):
        with pytest.raises(CatalogError, match="Límite"):
            with gate.reserve(roots[3]):
                pytest.fail("Fourth operation should not enter")
        with pytest.raises(CatalogError, match="operación en curso"):
            with gate.reserve(roots[0]):
                pytest.fail("Same resource should not enter")
    with gate.reserve(roots[3]):
        pass


def test_gate_releases_after_exception(tmp_path):
    gate = RepositoryGate(limit=1)
    with pytest.raises(RuntimeError, match="failure"):
        with gate.reserve(tmp_path):
            raise RuntimeError("failure")
    with gate.reserve(tmp_path):
        pass


def test_gate_uses_git_directory_identity(tmp_path, monkeypatch):
    gate = RepositoryGate()
    root_a = tmp_path / "a"
    root_b = tmp_path / "b"
    for root in (root_a, root_b):
        (root / ".git").mkdir(parents=True)
    original = type(root_a).stat
    shared_stat = (root_a / ".git").stat()

    def stat(path, *args, **kwargs):
        if path == root_b / ".git":
            return shared_stat
        return original(path, *args, **kwargs)

    monkeypatch.setattr(type(root_a), "stat", stat)
    with gate.reserve(root_a), pytest.raises(CatalogError, match="operación en curso"):
        with gate.reserve(root_b):
            pytest.fail("Shared Git identity should not enter")
