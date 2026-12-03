import re

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Request(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


# 비밀번호는 앞뒤 공백도 그대로 써야 하므로 Request의 공백 제거를 쓰지 않음
class Login(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=200)

    @field_validator("username")
    @classmethod
    def normalize(cls, v: str) -> str:
        return v.strip().lower()


class Register(BaseModel):
    username: str
    password: str = Field(min_length=8)
    nickname: str

    @field_validator("username")
    @classmethod
    def check_username(cls, v: str) -> str:
        v = v.strip().lower()
        if not re.fullmatch(r"[a-z0-9_]{4,20}", v):
            raise ValueError("아이디는 영문, 숫자, _ 로 4~20자입니다.")
        return v

    @field_validator("password")
    @classmethod
    def check_password(cls, v: str) -> str:
        if len(v.encode()) > 72:
            raise ValueError("비밀번호가 너무 깁니다.")
        return v

    @field_validator("nickname")
    @classmethod
    def check_nickname(cls, v: str) -> str:
        v = v.strip()
        if not 1 <= len(v) <= 20:
            raise ValueError("닉네임은 1~20자입니다.")
        return v


class PasswordConfirm(BaseModel):
    password: str = Field(min_length=1, max_length=200)


class GameCreate(Request):
    theme_id: int = 1


class InspectRequest(Request):
    object_key: str


class AnswerRequest(Request):
    answer: str = Field(min_length=1, max_length=100)


class ChatRequest(Request):
    message: str = Field(min_length=1, max_length=300)
