import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import core.db  # noqa: E402


@pytest.fixture(autouse=True)
def temp_database(tmp_path, monkeypatch):
    """Keep tests away from the real wingman.db."""
    monkeypatch.setattr(core.db, "DB_PATH", tmp_path / "test.db")
    core.db.initialize_database()
