import os
import subprocess
from pathlib import Path

import pytest

from backend.infrastructure.git import installation


def test_missing_git(monkeypatch):
    monkeypatch.setenv("PATH", "")
    assert installation.detect_git() == {
        "status": "not_found",
        "version": None,
        "path": None,
    }


def test_relative_path_is_ignored(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    name = "git.exe" if os.name == "nt" else "git"
    candidate = tmp_path / name
    candidate.touch()
    candidate.chmod(0o755)
    monkeypatch.setenv("PATH", os.pathsep.join([".", str(tmp_path)]))
    assert installation.find_git() is None


def test_probe_arguments_and_environment(monkeypatch, tmp_path):
    executable = tmp_path / "git"
    monkeypatch.setattr(installation, "find_git", lambda: executable)
    monkeypatch.setenv("GIT_DIR", "unexpected-repository")

    def run(args, **kwargs):
        assert args == [str(executable), "--version"]
        assert kwargs["shell"] is False
        assert kwargs["timeout"] == 5
        assert "GIT_DIR" not in kwargs["env"]
        assert kwargs["env"]["GIT_TERMINAL_PROMPT"] == "0"
        assert Path(kwargs["cwd"]).is_dir()
        return subprocess.CompletedProcess(
            args, 0, "git version 2.55.0.windows.5\n", ""
        )

    monkeypatch.setattr(installation.subprocess, "run", run)
    assert installation.detect_git() == {
        "status": "available",
        "version": "2.55.0.windows.5",
        "path": str(executable),
    }


@pytest.mark.parametrize(
    ("code", "output"), [(0, "unexpected"), (1, "git version 2.55.0")]
)
def test_invalid_version_result(monkeypatch, tmp_path, code, output):
    monkeypatch.setattr(installation, "find_git", lambda: tmp_path / "git")
    monkeypatch.setattr(
        installation.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess([], code, output, ""),
    )
    assert installation.detect_git()["status"] == "error"


@pytest.mark.parametrize("error", [OSError("failed"), subprocess.TimeoutExpired([], 5)])
def test_process_failure(monkeypatch, tmp_path, error):
    monkeypatch.setattr(installation, "find_git", lambda: tmp_path / "git")

    def run(*args, **kwargs):
        raise error

    monkeypatch.setattr(installation.subprocess, "run", run)
    assert installation.detect_git()["status"] == "error"
