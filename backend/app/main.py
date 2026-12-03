import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect as sa_inspect, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import auth, chatbot, config
from .auth import current_user
from .database import Base, SessionLocal, engine, get_db
from .models import (ChatLog, GameObject, GameSession, InventoryItem, Item, Puzzle,
                     SolvedPuzzle, Theme, User)
from .schemas import AnswerRequest, ChatRequest, GameCreate, InspectRequest
from .seed import seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    tables = sa_inspect(engine)
    if tables.has_table("game_sessions") and "user_id" not in {
            c["name"] for c in tables.get_columns("game_sessions")}:
        raise RuntimeError("로그인 추가 전의 DB입니다. backend/escape.db를 백업하거나 지운 뒤 다시 실행하세요.")
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
    yield


app = FastAPI(title="마법사의 서재 API", lifespan=lifespan)
app.include_router(auth.router)


def now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def seconds_since(start: datetime) -> int:
    return int((now() - start).total_seconds())


def load_game(game_id: str, user: User = Depends(current_user),
              db: Session = Depends(get_db)) -> GameSession:
    game = db.get(GameSession, game_id)
    if not game or game.user_id != user.id:
        raise HTTPException(404, "게임을 찾을 수 없습니다.")
    limit = db.get(Theme, game.theme_id).time_limit
    if game.status == "playing" and seconds_since(game.started_at) >= limit:
        game.status, game.elapsed = "failed", limit
        db.commit()
    return game


def playing_game(game: GameSession = Depends(load_game)) -> GameSession:
    if game.status != "playing":
        raise HTTPException(409, "이미 끝난 게임입니다.")
    return game


def solved_keys(db: Session, game: GameSession) -> set[str]:
    return set(db.scalars(select(SolvedPuzzle.puzzle_key).where(SolvedPuzzle.game_id == game.id)))


def owned_keys(db: Session, game: GameSession) -> list[str]:
    q = select(InventoryItem.item_key).where(InventoryItem.game_id == game.id).order_by(InventoryItem.id)
    return list(db.scalars(q))


def chat_logs(db: Session, game: GameSession) -> list[ChatLog]:
    return list(db.scalars(select(ChatLog).where(ChatLog.game_id == game.id).order_by(ChatLog.id)))


def game_state(db: Session, game: GameSession) -> dict:
    theme = db.get(Theme, game.theme_id)
    solved, owned = solved_keys(db, game), owned_keys(db, game)
    objects = []
    for obj in db.scalars(select(GameObject).where(GameObject.theme_id == theme.id)):
        puzzle = None
        if obj.puzzle_key:
            p = db.get(Puzzle, obj.puzzle_key)
            locked = bool(p.required_item and p.required_item not in owned)
            puzzle = {
                "key": p.key,
                "title": p.title,
                "solved": p.key in solved,
                "locked": locked,
                "prompt": None if locked else p.prompt,
                "required_item": db.get(Item, p.required_item).name if locked else None,
            }
        # 설명(단서)은 inspect 요청 때만 내려줍니다.
        objects.append({"key": obj.key, "name": obj.name, "icon": obj.icon,
                        "x": obj.x, "y": obj.y, "puzzle": puzzle})
    elapsed = game.elapsed if game.elapsed is not None else seconds_since(game.started_at)
    inventory = [db.get(Item, k) for k in owned]
    total = len(list(db.scalars(select(Puzzle.key).where(Puzzle.theme_id == theme.id))))
    return {
        "id": game.id,
        "nickname": db.get(User, game.user_id).nickname,
        "theme": {"id": theme.id, "name": theme.name, "intro": theme.intro},
        "status": game.status,
        "elapsed_seconds": elapsed,
        "remaining_seconds": max(theme.time_limit - elapsed, 0),
        "hints_left": config.HINT_LIMIT - game.hints_used,
        "solved_count": len(solved),
        "total_puzzles": total,
        "objects": objects,
        "inventory": [{"key": i.key, "name": i.name, "icon": i.icon, "description": i.description}
                      for i in inventory],
        "chat": [{"question": c.question, "reply": c.reply} for c in chat_logs(db, game)],
    }


@app.get("/api/themes")
def list_themes(db: Session = Depends(get_db)):
    return [{"id": t.id, "name": t.name, "intro": t.intro, "time_limit": t.time_limit}
            for t in db.scalars(select(Theme))]


@app.post("/api/games", status_code=201)
def create_game(body: GameCreate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not db.get(Theme, body.theme_id):
        raise HTTPException(404, "없는 테마입니다.")
    game = GameSession(id=str(uuid.uuid4()), theme_id=body.theme_id,
                       user_id=user.id, started_at=now())
    db.add(game)
    db.commit()
    return game_state(db, game)


@app.get("/api/games/{game_id}")
def get_game(game: GameSession = Depends(load_game), db: Session = Depends(get_db)):
    return game_state(db, game)


@app.post("/api/games/{game_id}/inspect")
def inspect(body: InspectRequest, game: GameSession = Depends(playing_game),
            db: Session = Depends(get_db)):
    obj = db.get(GameObject, body.object_key)
    if not obj or obj.theme_id != game.theme_id:
        raise HTTPException(404, "그런 사물은 없습니다.")
    return {"key": obj.key, "name": obj.name, "description": obj.description}


@app.post("/api/games/{game_id}/puzzles/{puzzle_key}/answer")
def answer(puzzle_key: str, body: AnswerRequest, game: GameSession = Depends(playing_game),
           db: Session = Depends(get_db)):
    puzzle = db.get(Puzzle, puzzle_key)
    if not puzzle or puzzle.theme_id != game.theme_id:
        raise HTTPException(404, "그런 퍼즐은 없습니다.")
    if puzzle.key in solved_keys(db, game):
        raise HTTPException(409, "이미 푼 퍼즐입니다.")
    if puzzle.required_item and puzzle.required_item not in owned_keys(db, game):
        raise HTTPException(403, "필요한 아이템이 없습니다.")
    if body.answer.replace(" ", "").upper() != puzzle.answer.upper():
        return {"correct": False, "message": "아무 일도 일어나지 않았다...", "state": game_state(db, game)}

    db.add(SolvedPuzzle(game_id=game.id, puzzle_key=puzzle.key))
    if puzzle.reward_item:
        db.add(InventoryItem(game_id=game.id, item_key=puzzle.reward_item))
    else:  # 보상이 없는 퍼즐 = 탈출구
        game.status, game.elapsed = "escaped", seconds_since(game.started_at)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "이미 푼 퍼즐입니다.")
    return {"correct": True, "message": puzzle.success_message, "state": game_state(db, game)}


@app.post("/api/games/{game_id}/chat")
def chat(body: ChatRequest, game: GameSession = Depends(playing_game), db: Session = Depends(get_db)):
    solved = solved_keys(db, game)
    puzzles = db.scalars(select(Puzzle).where(Puzzle.theme_id == game.theme_id).order_by(Puzzle.order))
    puzzle = next(p for p in puzzles if p.key not in solved)

    # 동시에 여러 번 눌러도 제한을 넘지 않도록 DB에서 먼저 횟수를 차감
    reserved = db.execute(
        update(GameSession)
        .where(GameSession.id == game.id, GameSession.hints_used < config.HINT_LIMIT)
        .values(hints_used=GameSession.hints_used + 1)
    )
    if reserved.rowcount == 0:
        raise HTTPException(429, "질문 횟수를 모두 사용했습니다.")
    db.commit()

    logs = chat_logs(db, game)
    # 같은 퍼즐을 물어볼수록 힌트가 한 단계씩 열림
    level = min(sum(c.puzzle_key == puzzle.key for c in logs) + 1, len(puzzle.hints))
    reply, mode = chatbot.ask(puzzle.title, puzzle.hints[:level],
                              [(c.question, c.reply) for c in logs], body.message)
    db.add(ChatLog(game_id=game.id, puzzle_key=puzzle.key, question=body.message, reply=reply))
    db.commit()
    db.refresh(game)
    return {"question": body.message, "reply": reply, "mode": mode,
            "hints_left": config.HINT_LIMIT - game.hints_used}


@app.get("/api/rankings")
def rankings(theme_id: int = 1, db: Session = Depends(get_db)):
    q = (select(GameSession, User.nickname)
         .join(User, User.id == GameSession.user_id)
         .where(GameSession.theme_id == theme_id, GameSession.status == "escaped")
         .order_by(GameSession.elapsed, GameSession.hints_used)
         .limit(10))
    return [{"nickname": nickname, "elapsed_seconds": g.elapsed, "hints_used": g.hints_used}
            for g, nickname in db.execute(q)]


# `npm run build` 결과가 있으면 FastAPI 하나로 화면까지 서비스
DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if DIST.exists():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="web")
