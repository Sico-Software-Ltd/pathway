import pytest


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Every test gets its own SQLite file."""
    from course_coach import config, db

    path = str(tmp_path / "test.db")
    monkeypatch.setattr(db, "settings", config.Settings(db_path=path))
    yield path
