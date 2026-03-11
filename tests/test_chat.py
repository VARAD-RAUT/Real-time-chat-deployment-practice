import os
import tempfile
from fastapi.testclient import TestClient

import main as app_main
import database


def test_health():
    client = TestClient(app_main.app)
    r = client.get('/health')
    assert r.status_code == 200
    assert r.json().get('status') == 'ok'


def test_database_storage(tmp_path):
    db_file = tmp_path / 'test_chat.db'
    database.init_db(str(db_file))
    database.save_message_sync('alice', 'hello world', '2026-03-10T00:00:00Z', str(db_file))
    msgs = database.get_last_messages_sync(10, str(db_file))
    assert len(msgs) == 1
    assert msgs[0]['username'] == 'alice'
    assert msgs[0]['message'] == 'hello world'
