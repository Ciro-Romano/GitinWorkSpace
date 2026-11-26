"""Detect Git without accessing a repository or accepting arbitrary commands."""

import os
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TypedDict


class GitInfo(TypedDict):
    status: str
    version: str | None
    path: str | None


def find_git() -> Path | None:
    """Look for Git in absolute PATH entries, never the implicit cwd."""
    executable = "git.exe" if os.name == "nt" else "git"
    current_directory = Path.cwd().resolve()
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        directory = Path(entry.strip('"'))
        if not directory.is_absolute():
            continue
        try:
            directory = directory.resolve(strict=True)
            if directory == current_directory:
                continue
            candidate = directory / executable
            if candidate.is_file() and os.access(candidate, os.X_OK):
                resolved = candidate.resolve(strict=True)
                if resolved.parent != current_directory:
                    return resolved
        except OSError, RuntimeError:
            continue
    return None


def detect_git() -> GitInfo:
    """Probe the installed executable with a fixed, non-repository command."""
    executable = find_git()
    if executable is None:
        return {"status": "not_found", "version": None, "path": None}

    env = {
        key: value
        for key, value in os.environ.items()
        if key.upper() in {"SYSTEMROOT", "WINDIR", "TEMP", "TMP", "TMPDIR"}
    }
    env.update(
        {
            "PATH": str(executable.parent),
            "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_TERMINAL_PROMPT": "0",
        }
    )
    try:
        with TemporaryDirectory(prefix="gitin-probe-") as directory:
            result = subprocess.run(
                [str(executable), "--version"],
                cwd=directory,
                env=env,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=5,
                check=False,
                shell=False,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
    except OSError, subprocess.TimeoutExpired:
        return {"status": "error", "version": None, "path": str(executable)}

    match = re.fullmatch(r"git version ([0-9][A-Za-z0-9.+_-]*)", result.stdout.strip())
    if result.returncode != 0 or match is None:
        return {"status": "error", "version": None, "path": str(executable)}

    return {
        "status": "available",
        "version": match.group(1),
        "path": str(executable),
    }
