"""비밀번호 해시, JWT 발급·검증, 인증 API."""
import uuid
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import config
from .database import get_db
from .models import ChatLog, GameSession, InventoryItem, RevokedToken, SolvedPuzzle, User
from .schemas import Login, PasswordConfirm, Register

router = APIRouter(prefix="/api")
bearer = HTTPBearer(auto_error=False)
ALGORITHM = "HS256"
# 없는 아이디도 같은 시간이 걸리도록 비교에 쓰는 가짜 해시
DUMMY_HASH = bcrypt.hashpw(b"dummy-password", bcrypt.gensalt()).decode()


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    raw = password.encode()
    return len(raw) <= 72 and bcrypt.checkpw(raw, hashed.encode())


def create_token(user_id: str) -> str:
    issued = datetime.now(timezone.utc)
    payload = {"sub": user_id, "jti": str(uuid.uuid4()), "iat": issued,
               "exp": issued + timedelta(minutes=config.JWT_EXPIRE_MINUTES)}
    return jwt.encode(payload, config.JWT_SECRET, algorithm=ALGORITHM)


def unauthorized(message: str = "로그인이 필요합니다.") -> HTTPException:
    return HTTPException(401, message, headers={"WWW-Authenticate": "Bearer"})


def token_payload(cred: HTTPAuthorizationCredentials | None = Depends(bearer),
                  db: Session = Depends(get_db)) -> dict:
    if not cred:
        raise unauthorized()
    try:
        payload = jwt.decode(cred.credentials, config.JWT_SECRET, algorithms=[ALGORITHM],
                             options={"require": ["sub", "jti", "exp"]})
    except jwt.InvalidTokenError:
        raise unauthorized("로그인이 만료되었습니다. 다시 로그인하세요.")
    if db.get(RevokedToken, payload["jti"]):
        raise unauthorized("로그아웃된 토큰입니다.")
    return payload


def current_user(payload: dict = Depends(token_payload), db: Session = Depends(get_db)) -> User:
    user = db.get(User, payload["sub"])
    if not user:
        raise unauthorized("존재하지 않는 계정입니다.")
    return user


def user_info(user: User) -> dict:
    return {"id": user.id, "username": user.username, "nickname": user.nickname}


def token_response(user: User) -> dict:
    return {"access_token": create_token(user.id), "token_type": "bearer", "user": user_info(user)}


@router.post("/auth/register", status_code=201)
def register(body: Register, db: Session = Depends(get_db)):
    user = User(id=str(uuid.uuid4()), username=body.username, nickname=body.nickname,
                password_hash=hash_password(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "이미 사용 중인 아이디입니다.")
    return token_response(user)


@router.post("/auth/login")
def login(body: Login, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == body.username))
    ok = verify_password(body.password, user.password_hash if user else DUMMY_HASH)
    if not user or not ok:
        raise unauthorized("아이디 또는 비밀번호가 틀렸습니다.")
    return token_response(user)


@router.post("/auth/logout", status_code=204)
def logout(payload: dict = Depends(token_payload), user: User = Depends(current_user),
           db: Session = Depends(get_db)):
    # 이미 만료된 폐기 기록은 함께 정리
    db.execute(delete(RevokedToken).where(
        RevokedToken.expires_at < datetime.now(timezone.utc).replace(tzinfo=None)))
    expires = datetime.fromtimestamp(payload["exp"], timezone.utc).replace(tzinfo=None)
    db.merge(RevokedToken(jti=payload["jti"], expires_at=expires))
    db.commit()
    return Response(status_code=204)


@router.get("/users/me")
def me(user: User = Depends(current_user)):
    return user_info(user)


@router.delete("/users/me", status_code=204)
def withdraw(body: PasswordConfirm, user: User = Depends(current_user), db: Session = Depends(get_db)):
    # 401이 아닌 403: 비밀번호를 잘못 쳤다고 로그아웃시키지 않음
    if not verify_password(body.password, user.password_hash):
        raise HTTPException(403, "비밀번호가 틀렸습니다.")
    games = select(GameSession.id).where(GameSession.user_id == user.id)
    for model in (ChatLog, InventoryItem, SolvedPuzzle):
        db.execute(delete(model).where(model.game_id.in_(games)))
    db.execute(delete(GameSession).where(GameSession.user_id == user.id))
    db.delete(user)
    db.commit()
    return Response(status_code=204)
