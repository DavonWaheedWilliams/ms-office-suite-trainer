import importlib.util
import sqlite3
import sys
import types
from pathlib import Path


def test_skill_lab_attempts_are_private_by_user(monkeypatch, tmp_path):
    db_path = tmp_path / 'trainer.db'
    with sqlite3.connect(db_path) as conn:
        conn.execute('CREATE TABLE users (id INTEGER PRIMARY KEY)')
        conn.executemany('INSERT INTO users (id) VALUES (?)', [(1,), (2,)])
    stub_db = types.ModuleType('database')
    def get_connection():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    stub_db.get_connection = get_connection
    stub_streamlit = types.ModuleType('streamlit')
    monkeypatch.setitem(sys.modules, 'database', stub_db)
    monkeypatch.setitem(sys.modules, 'streamlit', stub_streamlit)
    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root))
    spec = importlib.util.spec_from_file_location('_testing_skill_lab', root / 'skill_lab.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module._save(1, 'Scenario', 'Excel', 75, '3/4 correct')
    module._save(1, 'Office file', 'Word', 100, 'All checks passed')
    module._save(2, 'Scenario', 'Internet', 50, '1/2 correct')
    assert len(module._history(1)) == 2
    assert len(module._history(2)) == 1
    assert module._history(2)[0]['module'] == 'Internet'
