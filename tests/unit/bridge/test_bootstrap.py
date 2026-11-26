from backend.core.bootstrap import bootstrap


def test_bootstrap_initialization(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))

    paths = bootstrap()

    assert paths.root == tmp_path / "GitinWorkSpace"
    assert paths.database.is_file()
    assert paths.backups.is_dir()
    assert paths.logs.is_dir()
    assert paths.cache.is_dir()


def test_bootstrap_idempotency(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))

    first = bootstrap()
    second = bootstrap()

    assert first == second
    assert second.database.is_file()
