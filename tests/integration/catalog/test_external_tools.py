from unittest.mock import Mock

import pytest

from backend.application.repositories import external_tools
from backend.application.repositories.catalog import (
    CatalogError,
    list_catalog,
    register_repository,
)
from backend.application.repositories.concurrency import repository_gate
from backend.application.repositories.inspection import set_trust
from backend.infrastructure.persistence.sqlite.database import initialize_database


@pytest.fixture
def desktop_case(tmp_path, monkeypatch):
    database = tmp_path / "app.sqlite"
    initialize_database(database)
    root = tmp_path / "repo & folder"
    (root / ".git" / "objects").mkdir(parents=True)
    (root / ".git" / "refs" / "heads").mkdir(parents=True)
    (root / ".git" / "config").write_text(
        "[core]\n\trepositoryformatversion = 0\n", encoding="utf-8"
    )
    (root / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    rid = register_repository(database, root)
    set_trust(database, rid, "trusted")
    executable = tmp_path / "tools" / "Code.exe"
    executable.parent.mkdir()
    executable.touch()
    monkeypatch.setattr(external_tools, "_windows_candidates", lambda _: [executable])
    launch = Mock()
    monkeypatch.setattr(external_tools.subprocess, "Popen", launch)
    return database, rid, root, executable, launch


@pytest.mark.parametrize("tool", ["vscode", "vscode_insiders", "vscodium", "explorer"])
def test_open_folder_as_literal_argument(desktop_case, tool):
    database, rid, root, executable, launch = desktop_case
    external_tools.open_repository_tool(database, rid, tool)
    launch.assert_called_once_with(
        [str(executable), str(root)],
        cwd=executable.parent,
        shell=False,
        close_fds=True,
        creationflags=0,
    )


def test_terminal_uses_no_command_and_disables_autorun(desktop_case):
    database, rid, root, executable, launch = desktop_case
    external_tools.open_repository_tool(database, rid, "terminal")
    assert launch.call_args.args == ([str(executable), "/d"],)
    assert launch.call_args.kwargs["cwd"] == root
    assert launch.call_args.kwargs["shell"] is False


def test_untrusted_and_unknown_tool_rejected(desktop_case):
    database, rid, _, _, launch = desktop_case
    with pytest.raises(CatalogError, match="no admitida"):
        external_tools.open_repository_tool(database, rid, "cmd.exe /c anything")
    set_trust(database, rid, "restricted")
    with pytest.raises(CatalogError, match="Autorizá"):
        external_tools.open_repository_tool(database, rid, "vscode")
    launch.assert_not_called()


def test_changed_repository_revokes_trust(desktop_case):
    database, rid, root, _, launch = desktop_case
    (root / ".git").rename(root / ".git-old")
    with pytest.raises(CatalogError, match="Cambió"):
        external_tools.open_repository_tool(database, rid, "explorer")
    assert list_catalog(database)["repositories"][0]["trust_status"] == "pending"
    launch.assert_not_called()


def test_missing_or_repository_executable_rejected(desktop_case, monkeypatch):
    database, rid, root, executable, launch = desktop_case
    executable.unlink()
    with pytest.raises(CatalogError, match="No se encontró"):
        external_tools.open_repository_tool(database, rid, "vscode")
    local_exe = root / "Code.exe"
    local_exe.touch()
    monkeypatch.setattr(external_tools, "_windows_candidates", lambda _: [local_exe])
    with pytest.raises(CatalogError, match="No se encontró"):
        external_tools.open_repository_tool(database, rid, "vscode")
    launch.assert_not_called()


def test_busy_repository_and_failed_launch(desktop_case):
    database, rid, root, _, launch = desktop_case
    with repository_gate.reserve(root), pytest.raises(CatalogError, match="en curso"):
        external_tools.open_repository_tool(database, rid, "terminal")
    launch.assert_not_called()
    launch.side_effect = OSError("test")
    with pytest.raises(CatalogError, match="No se pudo iniciar"):
        external_tools.open_repository_tool(database, rid, "terminal")
    launch.side_effect = None
    external_tools.open_repository_tool(database, rid, "terminal")
