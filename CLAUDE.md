# 마법사의 서재 방탈출

FastAPI + SQLAlchemy(SQLite) REST API, React 19 + Tailwind 4 + Redux Toolkit(JavaScript), OpenAI Responses API 힌트 챗봇.

기능 명세와 알려진 제약은 `docs/SPEC.md`에 있다. 기능을 바꾸기 전에 읽는다.

## 명령어

```bash
# 백엔드 (backend/ 에서, 가상환경 활성화 후)
pip install -r requirements.txt
uvicorn app.main:app --reload     # :8000, API 문서 /docs
python -m pytest

# 프론트엔드 (frontend/ 에서)
npm install
npm run dev                       # :5173, /api 는 :8000 으로 프록시
npm run build                     # dist/ 가 있으면 FastAPI가 함께 서비스 (백엔드 재시작 필요)
```

## 구조

| 파일 | 책임 |
|---|---|
| `backend/app/main.py` | REST API, 게임 규칙, 타이머, 랭킹 |
| `backend/app/auth.py` | 비밀번호 해시, JWT, 가입·로그인·로그아웃·탈퇴 |
| `backend/app/models.py` | DB 테이블 |
| `backend/app/schemas.py` | 요청 검증 |
| `backend/app/seed.py` | 테마·사물·퍼즐·아이템 데이터 |
| `backend/app/chatbot.py` | OpenAI 호출, 오프라인 대체 |
| `backend/app/config.py` | 환경변수, 힌트 횟수 |
| `frontend/src/api.js` | fetch 래퍼 (API 호출은 여기에만) |
| `frontend/src/store/authSlice.js` | 로그인 상태, 401 처리 |
| `frontend/src/store/gameSlice.js` | 게임 상태, 비동기 thunk |
| `frontend/src/components/` | 화면 |

## 반드시 지킬 규칙

- 퍼즐 정답(`Puzzle.answer`)은 어떤 응답에도 넣지 않는다.
- 잠긴 퍼즐의 `prompt`와 사물의 `description`은 상태 응답에 넣지 않는다 (설명은 inspect로만).
- 챗봇에는 정답과 사물 설명을 전달하지 않는다. 공개된 단계의 힌트만 전달한다.
- OpenAI 키는 백엔드 `.env`에만 둔다. `.env`는 커밋하지 않는다.
- 정답 판정, 아이템 지급, 시간 종료는 서버가 결정한다. 프론트 타이머는 표시용이다.
- `OPENAI_API_KEY`가 비어 있어도 게임은 끝까지 플레이할 수 있어야 한다.
- 테스트는 실제 OpenAI API를 호출하지 않는다.
- 사용자별 데이터 API는 `current_user` 의존성을 쓰고 소유자를 확인한다 (게임은 `load_game`/`playing_game`).
- 비밀번호 해시와 `JWT_SECRET`은 응답과 로그에 남기지 않는다.
- 사용자에게 딸린 테이블을 추가하면 `auth.withdraw`의 삭제 대상에도 넣는다.

## 코드 관례

- UI 문구, 오류 메시지, 주석은 한국어.
- 상태를 바꾸는 API는 `playing_game` 의존성을 써서 끝난 게임을 409로 막는다.
- 서버 상태는 Redux에, 입력창 값 같은 화면 전용 상태는 컴포넌트 `useState`에 둔다.
- 스타일은 Tailwind 클래스로 작성한다.

## 주의

- DB 마이그레이션이 없다. 모델이나 `seed.py`를 바꾸면 `backend/escape.db`를 지워야 반영된다 (게임 기록도 삭제됨). 지우기 전에 사용자에게 확인한다.
- 탈출 판정은 "`reward_item`이 없는 퍼즐을 풀었는가"이다. 중간 퍼즐에는 반드시 보상이 있어야 한다.
- `seed.py`와 테스트에는 정답이 있다 (스포일러).

## 작업 방식

1. `docs/SPEC.md`에 변경할 동작을 먼저 적고 확인받는다.
2. 구현하고 `backend/tests/`에 테스트를 추가한다.
3. `python -m pytest`와 `npm run build`가 통과해야 완료다.
4. API, DB, 게임 규칙이 바뀌면 `docs/SPEC.md`와 `README.md`를 함께 고친다.
