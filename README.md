# 마법사의 서재 방탈출

FastAPI + SQLite(REST API) · React + TailwindCSS + Redux Toolkit · OpenAI 힌트 챗봇

## 준비물
Python 3.11 이상, Node.js 22 이상

## 실행

터미널 1 (백엔드)

    cd backend
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env
    uvicorn app.main:app --reload

터미널 2 (프론트엔드)

    cd frontend
    npm install
    npm run dev

게임: http://localhost:5173 · API 문서: http://localhost:8000/docs

## 로그인
회원가입 후 플레이합니다. `backend/.env`의 `JWT_SECRET`을 설정하세요(32자 이상). 비워 두면 서버를 재시작할 때마다 로그인이 풀립니다.

    python -c "import secrets; print(secrets.token_urlsafe(48))"

**이전 버전에서 올리는 경우:** 의존성을 다시 설치하고(`pip install -r requirements.txt`), `backend/escape.db`를 지우거나 이름을 바꾸세요(기존 기록은 옮겨지지 않습니다).

## 챗봇
`backend/.env`의 `OPENAI_API_KEY`를 비워 두면 저장된 힌트만 보여줍니다(요금 없음).
키를 넣으면 OpenAI가 답합니다. 모델은 `OPENAI_MODEL`로 바꿉니다. 수정 후 서버를 다시 시작하세요.

- 챗봇에는 정답을 주지 않고, 현재 퍼즐의 공개 단계 힌트만 전달합니다.
- 같은 퍼즐을 물을수록 힌트가 3단계까지 열립니다. 게임당 10회입니다.

## 구조

    backend/app/
      main.py      REST API, 게임 규칙, 타이머
      models.py    DB 테이블
      seed.py      방·퍼즐·정답·힌트 (스포일러!)
      chatbot.py   OpenAI 호출
    frontend/src/
      store/       Redux 상태와 API 비동기 처리
      components/  화면

## API

| 메서드 | 경로 | 설명 |
|---|---|---|
| POST | /api/auth/register | 회원가입 |
| POST | /api/auth/login | 로그인 |
| POST | /api/auth/logout | 로그아웃 |
| DELETE | /api/users/me | 회원탈퇴 |
| GET | /api/users/me | 내 정보 |
| GET | /api/themes | 테마 목록 |
| POST | /api/games | 게임 시작 |
| GET | /api/games/{id} | 진행 상태 |
| POST | /api/games/{id}/inspect | 사물 조사 |
| POST | /api/games/{id}/puzzles/{key}/answer | 정답 제출 |
| POST | /api/games/{id}/chat | 힌트 챗봇 |
| GET | /api/rankings | 랭킹 |

## 테스트

    cd backend && python -m pytest

## 퍼즐 수정
`backend/app/seed.py`를 고친 뒤 `backend/escape.db`를 지우고 서버를 다시 시작합니다(기록도 지워집니다).

## 아직 없는 것
비밀번호 변경·찾기, 여러 테마 선택 화면, DB 마이그레이션, 요청 속도 제한.
챗봇 제한은 게임당이라 새 게임을 반복하면 늘어납니다. 공개 서버에 올리기 전에 속도 제한을 추가하세요.
