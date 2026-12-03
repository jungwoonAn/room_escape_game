import logging
import os
import secrets

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./escape.db")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
HINT_LIMIT = 10  # 게임당 챗봇 질문 횟수 (비용 제한)

JWT_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))
JWT_SECRET = os.getenv("JWT_SECRET", "")
if not JWT_SECRET:
    JWT_SECRET = secrets.token_urlsafe(48)
    logging.getLogger("uvicorn.error").warning(
        "JWT_SECRET이 없어 임시 키를 씁니다. 서버를 재시작하면 모든 로그인이 풀립니다.")
elif len(JWT_SECRET) < 32:
    raise RuntimeError("JWT_SECRET은 32자 이상이어야 합니다.")
