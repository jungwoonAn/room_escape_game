from pydantic import BaseModel, ConfigDict, Field


class Request(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


class GameCreate(Request):
    nickname: str = Field(min_length=1, max_length=20)
    theme_id: int = 1


class InspectRequest(Request):
    object_key: str


class AnswerRequest(Request):
    answer: str = Field(min_length=1, max_length=100)


class ChatRequest(Request):
    message: str = Field(min_length=1, max_length=300)
