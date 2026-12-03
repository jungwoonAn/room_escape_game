import os
import tempfile
import uuid
from datetime import timedelta

os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ["OPENAI_API_KEY"] = ""  # 테스트에서는 요금이 나가지 않음
os.environ["JWT_SECRET"] = "test-secret-" * 4

import pytest
from fastapi.testclient import TestClient

from app import config
from app.database import SessionLocal
from app.main import app
from app.models import GameSession
from app.seed import PUZZLES


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def register(client, nickname="tester", password="password123"):
    username = "u" + uuid.uuid4().hex[:12]
    res = client.post("/api/auth/register",
                      json={"username": username, "password": password, "nickname": nickname})
    assert res.status_code == 201, res.text
    return username, {"Authorization": f"Bearer {res.json()['access_token']}"}


def start(client, name="tester"):
    client.headers.update(register(client, name)[1])
    return client.post("/api/games", json={}).json()["id"]


def submit(client, gid, key, value):
    return client.post(f"/api/games/{gid}/puzzles/{key}/answer", json={"answer": value})


def test_full_escape(client):
    gid = start(client)
    for key, _, _, _, answer, *_ in PUZZLES:
        res = submit(client, gid, key, answer.lower())
        assert res.json()["correct"], key
    assert res.json()["state"]["status"] == "escaped"
    assert client.get("/api/rankings").json()[0]["nickname"] == "tester"
    assert submit(client, gid, "door", "OPEN").status_code == 409


def test_wrong_answer_and_lock(client):
    gid = start(client)
    assert submit(client, gid, "drawer", "0000").json()["correct"] is False
    assert submit(client, gid, "door", "OPEN").status_code == 403


def test_answers_and_locked_prompts_are_hidden(client):
    state = client.get(f"/api/games/{start(client)}").json()
    assert "answer" not in str(state) and "7532" not in str(state)
    door = next(o for o in state["objects"] if o["key"] == "door_obj")
    assert door["puzzle"]["locked"] and door["puzzle"]["prompt"] is None


def test_hint_levels_and_limit(client):
    gid = start(client)
    replies = [client.post(f"/api/games/{gid}/chat", json={"message": "힌트"}).json()
               for _ in range(config.HINT_LIMIT)]
    assert replies[0]["reply"] != replies[1]["reply"] != replies[2]["reply"]
    assert replies[-1]["hints_left"] == 0
    assert client.post(f"/api/games/{gid}/chat", json={"message": "또"}).status_code == 429


def test_timeout(client):
    gid = start(client)
    with SessionLocal() as db:
        db.get(GameSession, gid).started_at -= timedelta(hours=1)
        db.commit()
    assert client.get(f"/api/games/{gid}").json()["status"] == "failed"
    assert submit(client, gid, "drawer", "7532").status_code == 409


def test_validation(client):
    client.headers.update(register(client)[1])
    assert client.get("/api/games/none").status_code == 404
