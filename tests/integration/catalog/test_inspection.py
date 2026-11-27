import subprocess

import pytest

from backend.application.repositories.catalog import (
    CatalogError,
    list_catalog,
    register_repository,
)
from backend.application.repositories.inspection import (
    inspect_diff,
    inspect_history,
    inspect_repository,
    parse_status,
    set_trust,
)
from backend.application.repositories.writes import (
    change_index,
    create_commit,
    preview_commit,
)
from backend.infrastructure.git.installation import find_git
from backend.infrastructure.persistence.sqlite.database import initialize_database


@pytest.fixture
def repository(tmp_path, monkeypatch):
    executable = find_git()
    if executable is None:
        pytest.skip("Git not installed")
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "no-config"))
    root = tmp_path / "repo"
    root.mkdir()

    def git(*args):
        subprocess.run(
            [str(executable), *args], cwd=root, check=True, capture_output=True
        )

    git("init", "-b", "main")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.invalid")
    (root / "tracked.txt").write_text("initial", encoding="utf-8")
    git("add", "tracked.txt")
    git("commit", "-m", "initial")
    db = tmp_path / "test.sqlite"
    initialize_database(db)
    rid = register_repository(db, root)
    return db, rid, root, git


def test_pending_blocks_read(repository):
    db, rid, _, _ = repository
    with pytest.raises(CatalogError):
        inspect_repository(db, rid)


def test_real_status(repository):
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    assert inspect_repository(db, rid) == {"branch": "main", "files": [], "clean": True}
    (root / "tracked.txt").write_text("staged", encoding="utf-8")
    git("add", "tracked.txt")
    (root / "tracked.txt").write_text("unstaged", encoding="utf-8")
    (root / "new file.txt").write_text("new", encoding="utf-8")
    result = inspect_repository(db, rid)
    assert {f["path"]: f["code"] for f in result["files"]} == {
        "tracked.txt": "MM",
        "new file.txt": "??",
    }
    assert not result["clean"]


def test_revoke(repository):
    db, rid, _, _ = repository
    set_trust(db, rid, "trusted")
    assert list_catalog(db)["repositories"][0]["trust_status"] == "trusted"
    set_trust(db, rid, "restricted")
    with pytest.raises(CatalogError):
        inspect_repository(db, rid)


def test_identity_changed(repository):
    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    (root / ".git").rename(root / ".git-old")
    with pytest.raises(CatalogError):
        inspect_repository(db, rid)
    assert list_catalog(db)["repositories"][0]["trust_status"] == "pending"


def test_filter_config_blocked(repository):
    db, rid, _, git = repository
    set_trust(db, rid, "trusted")
    git("config", "filter.example.clean", "invalid-command")
    with pytest.raises(CatalogError, match="Configuración Git"):
        inspect_repository(db, rid)


def test_parse_rename_and_unborn():
    result = parse_status(b"## No commits yet on main\0R  new.txt\0old.txt\0")
    assert result["branch"] == "main"
    assert result["files"][0]["original_path"] == "old.txt"


def test_history_real(repository):
    db, rid, _, _ = repository
    with pytest.raises(CatalogError):
        inspect_history(db, rid)
    set_trust(db, rid, "trusted")
    result = inspect_history(db, rid)
    assert result["branch"] == "main"
    assert result["commits"][0]["subject"] == "initial"
    assert result["commits"][0]["author"] == "Test"
    assert not result["has_more"]


def test_diff_real(repository):
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    (root / "tracked.txt").write_text("staged\n", encoding="utf-8")
    git("add", "tracked.txt")
    (root / "tracked.txt").write_text("unstaged\n", encoding="utf-8")
    assert "+staged" in inspect_diff(db, rid, "tracked.txt", "staged")["text"]
    assert "+unstaged" in inspect_diff(db, rid, "tracked.txt", "unstaged")["text"]
    with pytest.raises(CatalogError):
        inspect_diff(db, rid, "../outside", "unstaged")
    with pytest.raises(CatalogError):
        inspect_diff(db, rid, "tracked.txt", "other")
    set_trust(db, rid, "restricted")
    with pytest.raises(CatalogError):
        inspect_diff(db, rid, "tracked.txt", "unstaged")


def test_untracked_diff_rejected(repository):
    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    (root / "new.txt").write_text("new", encoding="utf-8")
    with pytest.raises(CatalogError):
        inspect_diff(db, rid, "new.txt", "unstaged")


def test_history_multiple(repository):
    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    (root / "tracked.txt").write_text("second", encoding="utf-8")
    git("add", "tracked.txt")
    git("commit", "-m", "second: revisión")
    result = inspect_history(db, rid)
    assert [c["subject"] for c in result["commits"]] == ["second: revisión", "initial"]


def test_stage_unstage_commit(repository):
    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    (root / "tracked.txt").write_text("second", encoding="utf-8")
    (root / "new.txt").write_text("new", encoding="utf-8")
    status = change_index(db, rid, "tracked.txt", "stage")
    assert {f["path"]: f["code"] for f in status["files"]}["tracked.txt"] == "M "
    change_index(db, rid, "tracked.txt", "unstage")
    assert (root / "tracked.txt").read_text() == "second"
    change_index(db, rid, "tracked.txt", "stage")
    preview = preview_commit(db, rid)
    assert preview["paths"] == ["tracked.txt"]
    status = create_commit(db, rid, "Second commit", preview["token"])
    assert status["files"][0]["path"] == "new.txt"
    assert inspect_history(db, rid)["commits"][0]["subject"] == "Second commit"


def test_stale_commit_preview(repository):
    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    (root / "tracked.txt").write_text("second", encoding="utf-8")
    change_index(db, rid, "tracked.txt", "stage")
    preview = preview_commit(db, rid)
    (root / "tracked.txt").write_text("third", encoding="utf-8")
    change_index(db, rid, "tracked.txt", "stage")
    with pytest.raises(CatalogError, match="Cambió el índice"):
        create_commit(db, rid, "Rejected", preview["token"])
    assert len(inspect_history(db, rid)["commits"]) == 1


def test_write_requires_trust(repository):
    db, rid, root, _ = repository
    (root / "new.txt").write_text("new", encoding="utf-8")
    with pytest.raises(CatalogError):
        change_index(db, rid, "new.txt", "stage")


def test_write_blocks_hook(repository):
    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    (root / ".git" / "hooks" / "pre-commit").write_text("hook", encoding="utf-8")
    (root / "new.txt").write_text("new", encoding="utf-8")
    with pytest.raises(CatalogError, match="hooks activos"):
        change_index(db, rid, "new.txt", "stage")


def test_write_rejects_path_and_action(repository):
    db, rid, _, _ = repository
    set_trust(db, rid, "trusted")
    with pytest.raises(CatalogError):
        change_index(db, rid, "../outside", "stage")
    with pytest.raises(CatalogError):
        change_index(db, rid, "tracked.txt", "discard")


def test_stage_new_then_unstage(repository):
    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    (root / "new file.txt").write_text("new", encoding="utf-8")
    change_index(db, rid, "new file.txt", "stage")
    status = change_index(db, rid, "new file.txt", "unstage")
    assert status["files"][0]["code"] == "??"
    assert (root / "new file.txt").read_text() == "new"


def test_local_identity_configuration(repository):
    from backend.application.repositories.identity import get_identity, save_identity

    db, rid, root, git = repository
    with pytest.raises(CatalogError):
        get_identity(db, rid)
    set_trust(db, rid, "trusted")
    git("config", "--local", "--unset-all", "user.email")
    assert not get_identity(db, rid)["ready"]
    (root / "tracked.txt").write_text("second", encoding="utf-8")
    change_index(db, rid, "tracked.txt", "stage")
    with pytest.raises(CatalogError, match="identidad"):
        preview_commit(db, rid)
    identity = save_identity(db, rid, "Autor Prueba", "author@example.invalid")
    assert identity["ready"]
    assert get_identity(db, rid) == identity
    preview = preview_commit(db, rid)
    assert preview["author_name"] == "Autor Prueba"
    create_commit(db, rid, "Identity test", preview["token"])
    assert inspect_history(db, rid)["commits"][0]["author"] == "Autor Prueba"


def test_identity_validation_and_changed_preview(repository):
    from backend.application.repositories.identity import get_identity, save_identity

    db, rid, root, _ = repository
    with pytest.raises(CatalogError):
        save_identity(db, rid, "Test", "test@example.invalid")
    set_trust(db, rid, "trusted")
    original = get_identity(db, rid)
    for name, email in [("bad\nname", "a@b"), ("Test", "invalid")]:
        with pytest.raises(CatalogError):
            save_identity(db, rid, name, email)
    assert get_identity(db, rid) == original
    (root / "tracked.txt").write_text("second", encoding="utf-8")
    change_index(db, rid, "tracked.txt", "stage")
    preview = preview_commit(db, rid)
    save_identity(db, rid, "New Author", "new@example.invalid")
    with pytest.raises(CatalogError):
        create_commit(db, rid, "Stale author", preview["token"])


def test_security_config_read_outside_repository(repository, monkeypatch):
    from pathlib import Path

    from backend.application.repositories import inspection

    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    git("config", "include.path", str(root / "other-config"))
    (root / "other-config").write_text("[core]\n\tbare = true\n", encoding="utf-8")
    original = inspection._capture
    calls = []

    def capture(command, cwd, env, **kwargs):
        calls.append(command)
        assert not Path(cwd).is_relative_to(root)
        assert "--file" in command and "--no-includes" in command
        assert env["GIT_CONFIG_NOSYSTEM"] == "1"
        return original(command, cwd, env, **kwargs)

    monkeypatch.setattr(inspection, "_capture", capture)
    with pytest.raises(CatalogError, match="Configuración Git"):
        inspect_repository(db, rid)
    assert len(calls) == 1


@pytest.mark.parametrize(
    "name", ["objects/info/alternates", "info/grafts", "config.worktree"]
)
def test_security_external_metadata_revokes_trust(repository, name):
    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    target = root / ".git" / name
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text("external", encoding="utf-8")
    with pytest.raises(CatalogError, match="Metadatos Git externos"):
        inspect_repository(db, rid)
    assert list_catalog(db)["repositories"][0]["trust_status"] == "pending"


def test_security_hardlinked_config_rejected(repository):
    import os

    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    config = root / ".git" / "config"
    try:
        os.link(config, root.parent / "linked-config")
    except OSError:
        pytest.skip("El sistema no admite enlaces físicos.")
    with pytest.raises(CatalogError, match="enlaces físicos"):
        inspect_repository(db, rid)
    assert list_catalog(db)["repositories"][0]["trust_status"] == "pending"


def test_security_redirected_index_rejected(repository):
    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    index = root / ".git" / "index"
    external = root.parent / "external-index"
    index.rename(external)
    try:
        index.symlink_to(external)
    except OSError:
        pytest.skip("El sistema no admite enlaces simbólicos.")
    with pytest.raises(CatalogError, match="Metadatos Git redirigidos"):
        inspect_repository(db, rid)
    assert list_catalog(db)["repositories"][0]["trust_status"] == "pending"


def test_security_git_executable_inside_repository_rejected(repository, monkeypatch):
    from backend.application.repositories import inspection

    db, rid, root, _ = repository
    set_trust(db, rid, "trusted")
    monkeypatch.setattr(inspection, "find_git", lambda: root / "git.exe")
    with pytest.raises(CatalogError, match="Git no puede ejecutarse"):
        inspect_repository(db, rid)


def test_security_replacement_objects_ignored(repository):
    from backend.application.repositories.inspection import _run, _trusted_query

    db, rid, root, git = repository
    set_trust(db, rid, "trusted")
    (root / "tracked.txt").write_text("second", encoding="utf-8")
    git("add", "tracked.txt")
    git("commit", "-m", "second")
    git("replace", "HEAD", "HEAD~1")
    with _trusted_query(db, rid) as (path, executable):
        raw = _run(path, executable, ["show", "-s", "--format=%s", "HEAD"])
        assert raw.strip() == b"second"
    assert inspect_history(db, rid)["commits"][0]["subject"] == "second"
