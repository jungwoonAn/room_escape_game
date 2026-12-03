from datetime import datetime

from sqlalchemy import JSON, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    username: Mapped[str] = mapped_column(String(20), unique=True)
    nickname: Mapped[str] = mapped_column(String(20))
    password_hash: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class RevokedToken(Base):
    __tablename__ = "revoked_tokens"
    jti: Mapped[str] = mapped_column(String(36), primary_key=True)
    expires_at: Mapped[datetime]


class Theme(Base):
    __tablename__ = "themes"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    intro: Mapped[str] = mapped_column(Text)
    time_limit: Mapped[int]  # 초


class Item(Base):
    __tablename__ = "items"
    key: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    icon: Mapped[str] = mapped_column(String(10))
    description: Mapped[str] = mapped_column(Text)


class Puzzle(Base):
    __tablename__ = "puzzles"
    key: Mapped[str] = mapped_column(String(50), primary_key=True)
    theme_id: Mapped[int] = mapped_column(ForeignKey("themes.id"))
    order: Mapped[int]
    title: Mapped[str] = mapped_column(String(100))
    prompt: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(String(100))  # 서버 밖으로 내보내지 않음
    required_item: Mapped[str | None] = mapped_column(ForeignKey("items.key"))
    reward_item: Mapped[str | None] = mapped_column(ForeignKey("items.key"))
    success_message: Mapped[str] = mapped_column(Text)
    hints: Mapped[list] = mapped_column(JSON)


class GameObject(Base):
    __tablename__ = "objects"
    key: Mapped[str] = mapped_column(String(50), primary_key=True)
    theme_id: Mapped[int] = mapped_column(ForeignKey("themes.id"))
    name: Mapped[str] = mapped_column(String(50))
    icon: Mapped[str] = mapped_column(String(10))
    x: Mapped[int]  # 화면 위치 (%)
    y: Mapped[int]
    description: Mapped[str] = mapped_column(Text)
    puzzle_key: Mapped[str | None] = mapped_column(ForeignKey("puzzles.key"))


class GameSession(Base):
    __tablename__ = "game_sessions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    theme_id: Mapped[int] = mapped_column(ForeignKey("themes.id"))
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(10), default="playing")  # playing/escaped/failed
    started_at: Mapped[datetime]  # UTC
    elapsed: Mapped[int | None]
    hints_used: Mapped[int] = mapped_column(default=0)


class SolvedPuzzle(Base):
    __tablename__ = "solved_puzzles"
    __table_args__ = (UniqueConstraint("game_id", "puzzle_key"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    game_id: Mapped[str] = mapped_column(ForeignKey("game_sessions.id"))
    puzzle_key: Mapped[str] = mapped_column(ForeignKey("puzzles.key"))


class InventoryItem(Base):
    __tablename__ = "inventory"
    __table_args__ = (UniqueConstraint("game_id", "item_key"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    game_id: Mapped[str] = mapped_column(ForeignKey("game_sessions.id"))
    item_key: Mapped[str] = mapped_column(ForeignKey("items.key"))


class ChatLog(Base):
    __tablename__ = "chat_logs"
    id: Mapped[int] = mapped_column(primary_key=True)
    game_id: Mapped[str] = mapped_column(ForeignKey("game_sessions.id"))
    puzzle_key: Mapped[str] = mapped_column(String(50))
    question: Mapped[str] = mapped_column(Text)
    reply: Mapped[str] = mapped_column(Text)
