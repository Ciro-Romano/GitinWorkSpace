import json

import pytest

from backend.application.preferences import (
    DEFAULTS,
    PreferenceError,
    get_preferences,
    save_last_repository,
    save_preference,
)
from backend.application.repositories.catalog import (
    list_catalog,
    manage_workspace,
    register_repository,
)
from backend.infrastructure.persistence.sqlite.database import (
    database_connection,
    initialize_database,
)


@pytest.fixture
def db(tmp_path):
    database = tmp_path / "preferences.sqlite"
    initialize_database(database)
    return database


def make_repository(db, root):
    (root / ".git" / "objects").mkdir(parents=True)
    (root / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    return register_repository(db, root)


def test_defaults_and_persistence(db):
    assert get_preferences(db) == DEFAULTS
    for key, value in (
        ("theme", "dark"),
        ("density", "compact"),
        ("sidebar_compact", True),
        ("operations_panel_open", True),
        ("editor", "vscodium"),
    ):
        save_preference(db, key, value)
    initialize_database(db)
    assert get_preferences(db) == {
        "theme": "dark",
        "density": "compact",
        "sidebar_compact": True,
        "operations_panel_open": True,
        "editor": "vscodium",
    }


def test_invalid_settings_are_rejected(db):
    for key, value in (
        ("theme", "invalid"),
        ("theme", []),
        ("density", None),
        ("sidebar_compact", 1),
        ("operations_panel_open", "true"),
        ("workspace.active_id", 2),
        ([], "dark"),
        ("editor", "cmd.exe"),
    ):
        with pytest.raises(PreferenceError):
            save_preference(db, key, value)
    assert get_preferences(db) == DEFAULTS


def test_invalid_stored_values_fall_back_without_rewriting(db):
    with database_connection(db) as conn:
        conn.execute("UPDATE preferences SET value='123' WHERE key='interface.theme'")
        conn.execute("DELETE FROM preferences WHERE key='interface.density'")
    assert get_preferences(db) == DEFAULTS
    with database_connection(db) as conn:
        assert (
            conn.execute(
                "SELECT value FROM preferences WHERE key='interface.theme'"
            ).fetchone()[0]
            == "123"
        )


def test_last_repository_independent_by_workspace(db, tmp_path):
    general = list_catalog(db)["workspace"]["id"]
    first = make_repository(db, tmp_path / "first")
    save_last_repository(db, general, first)
    manage_workspace(db, "create", name="Work")
    other = list_catalog(db)["workspace"]["id"]
    second = make_repository(db, tmp_path / "second")
    assert list_catalog(db)["last_repository_id"] is None
    with pytest.raises(PreferenceError):
        save_last_repository(db, other, first)
    save_last_repository(db, other, second)
    initialize_database(db)
    assert list_catalog(db)["last_repository_id"] == second
    manage_workspace(db, "switch", general)
    assert list_catalog(db)["last_repository_id"] == first


def test_detach_and_delete_forget_selection(db, tmp_path):
    general = list_catalog(db)["workspace"]["id"]
    rid = make_repository(db, tmp_path / "repo")
    manage_workspace(db, "create", name="Work")
    wid = list_catalog(db)["workspace"]["id"]
    manage_workspace(db, "attach", wid, repository_id=rid)
    save_last_repository(db, wid, rid)
    save_last_repository(db, general, rid)
    manage_workspace(db, "detach", wid, repository_id=rid)
    assert list_catalog(db)["last_repository_id"] is None
    manage_workspace(db, "delete", wid)
    assert list_catalog(db)["last_repository_id"] == rid
    with database_connection(db) as conn:
        mapping = json.loads(
            conn.execute(
                "SELECT value FROM preferences "
                "WHERE key='workspace.last_repository_by_id'"
            ).fetchone()[0]
        )
        assert mapping == {str(general): rid}


def test_stale_and_invalid_selection(db):
    wid = list_catalog(db)["workspace"]["id"]
    with pytest.raises(PreferenceError):
        save_last_repository(db, True, 1)
    with database_connection(db) as conn:
        conn.execute(
            "UPDATE preferences SET value=? "
            "WHERE key='workspace.last_repository_by_id'",
            (json.dumps({str(wid): 999}),),
        )
    assert list_catalog(db)["last_repository_id"] is None
