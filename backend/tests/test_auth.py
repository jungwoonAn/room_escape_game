from datetime import datetime, timedelta, timezone

import jwt
from sqlalchemy import func, select

from test_game import client, register, start, submit  # noqa: F401  (환경변수 설정 포함)

from app import config
from app.database import SessionLocal
from app.models import ChatLog, GameSession, User


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def login(client, username, password="password123"):
    return client.post("/api/auth/login", json={"username": username, "password": password})


def test_register_and_login(client):
    username, headers = register(client, "마법사")
    assert client.get("/api/users/me", headers=headers).json()["nickname"] == "마법사"
    assert login(client, username.upper()).status_code == 200
    wrong, unknown = login(client, username, "wrong-password"), login(client, "nobody_here")
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()
    assert login(client, username, "x" * 100).status_code == 401
    with SessionLocal() as db:
        assert db.scalar(select(User.password_hash).where(User.username == username)) != "password123"


def test_register_validation_and_duplicate(client):
    username, _ = register(client)
    body = {"username": username, "password": "password123", "nickname": "n"}
    assert client.post("/api/auth/register", json=body).status_code == 409
    for bad in [{"username": "ab"}, {"password": "short"}, {"password": "가" * 25}, {"nickname": "  "}]:
        res = client.post("/api/auth/register", json={**body, "username": "newuser1", **bad})
        assert res.status_code == 422, bad


def test_game_requires_valid_token(client):
    assert client.post("/api/games", json={}).status_code == 401
    assert client.post("/api/games", json={}, headers=bearer("garbage")).status_code == 401
    _, headers = register(client)
    user_id = client.get("/api/users/me", headers=headers).json()["id"]
    past = datetime.now(timezone.utc) - timedelta(minutes=1)
    expired = jwt.encode({"sub": user_id, "jti": "j", "exp": past}, config.JWT_SECRET, "HS256")
    forged = jwt.encode({"sub": user_id, "jti": "j", "exp": past + timedelta(days=1)}, "z" * 48, "HS256")
    for token in (expired, forged):
        assert client.get("/api/users/me", headers=bearer(token)).status_code == 401


def test_cannot_touch_other_users_game(client):
    gid = start(client)
    client.headers.update(register(client)[1])
    assert client.get(f"/api/games/{gid}").status_code == 404
    assert submit(client, gid, "drawer", "7532").status_code == 404


def test_logout_revokes_only_that_token(client):
    username, first = register(client)
    second = bearer(login(client, username).json()["access_token"])
    assert client.post("/api/auth/logout", headers=first).status_code == 204
    assert client.get("/api/users/me", headers=first).status_code == 401
    assert client.get("/api/users/me", headers=second).status_code == 200


def test_withdraw_deletes_everything(client):
    gid = start(client)
    client.post(f"/api/games/{gid}/chat", json={"message": "힌트"})
    submit(client, gid, "drawer", "7532")
    username = client.get("/api/users/me").json()["username"]

    bad = client.request("DELETE", "/api/users/me", json={"password": "wrong-password"})
    assert bad.status_code == 403
    ok = client.request("DELETE", "/api/users/me", json={"password": "password123"})
    assert ok.status_code == 204
    assert client.get("/api/users/me").status_code == 401
    assert login(client, username).status_code == 401
    with SessionLocal() as db:
        assert db.get(GameSession, gid) is None
        assert db.scalar(select(func.count()).select_from(ChatLog).where(ChatLog.game_id == gid)) == 0
    again = {"username": username, "password": "password123", "nickname": "again"}
    assert client.post("/api/auth/register", json=again).status_code == 201
