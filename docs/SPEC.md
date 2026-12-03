# 마법사의 서재 방탈출 명세

- 1~6장: **현재 구현된 동작**
- 7장: 확장할 때 걸리는 제약
- 8~9장: 확장 후보(미정)와 새 기능 작성 양식

## 1. 개요

플레이어는 로그인한 뒤 20분 안에 서재의 퍼즐 4개를 순서대로 풀고 탈출한다.

### 1.1 계정과 인증

- 회원가입: 아이디(영문 소문자·숫자·`_`, 4~20자, 대문자는 소문자로 변환), 비밀번호(8자 이상, UTF-8 72바이트 이하), 닉네임(1~20자). 가입하면 바로 로그인된다. 아이디 중복은 409, 닉네임 중복은 허용.
- 비밀번호는 bcrypt 해시로만 저장한다.
- 로그인: JWT(HS256) access token 발급. 유효 시간 기본 24시간(`JWT_EXPIRE_MINUTES`). refresh token은 없다. 아이디가 없을 때와 비밀번호가 틀렸을 때의 응답은 같다.
- 토큰 내용: `sub`(사용자 UUID), `jti`, `iat`, `exp`. 요청 헤더는 `Authorization: Bearer <token>`.
- 로그아웃: 해당 토큰의 `jti`를 `revoked_tokens`에 저장해 만료 전에도 거절한다. 다른 기기의 토큰은 유지된다.
- 회원탈퇴: 비밀번호를 다시 확인한다. 계정과 그 사용자의 게임·채팅·랭킹 기록을 **모두 삭제**한다(복구 불가). 남은 토큰은 모두 거절되고, 같은 아이디로 다시 가입할 수 있다.
- 게임 API는 로그인이 필요하다. 남의 게임 ID는 404. 테마 목록과 랭킹은 공개.
- 프론트는 토큰을 `localStorage`에 저장한다. 401을 받으면 로그인 화면으로 돌아간다.
- `JWT_SECRET`(32자 이상)이 비어 있으면 서버가 임시 키를 만든다. 재시작하면 모든 로그인이 풀린다.
- 하지 않는 것: 비밀번호 변경·찾기, 이메일 인증, 소셜 로그인, 로그인 시도 제한.

## 2. 게임 규칙

- 상태: `playing` → `escaped`(마지막 퍼즐 해결) 또는 `failed`(시간 초과). 끝난 상태는 바뀌지 않는다.
- 타이머: 서버에 저장한 시작 시각(UTC) 기준. 게임을 조회하거나 조작할 때 만료를 판정한다.
- 정답 비교: 공백 제거 후 대소문자 무시. 오답 횟수 제한과 벌점은 없다.
- 아이템: 퍼즐 보상으로만 얻는다. 사용해도 사라지지 않는다.
- 진행 순서: 각 퍼즐은 앞 퍼즐의 보상 아이템이 있어야 열린다.

| 순서 | key | 퍼즐 | 필요 아이템 | 보상 |
|---|---|---|---|---|
| 1 | drawer | 잠긴 서랍 | 없음 | silver_key |
| 2 | cabinet | 연금술 약장 | silver_key | crystal_lens |
| 3 | grimoire | 봉인된 마법서 | crystal_lens | rune_tablet |
| 4 | door | 마법의 문 | rune_tablet | 없음 (탈출) |

문제, 정답, 단서, 힌트 원문은 `backend/app/seed.py`가 기준이다.

- 랭킹: 탈출한 게임 상위 10개. 경과 시간, 그다음 힌트 사용 횟수 순.
- 이어하기: 브라우저 `localStorage`에 사용자별로 게임 ID를 저장한다. "포기"는 ID만 지우며 서버 기록은 시간이 지난 뒤 조회될 때까지 `playing`으로 남는다.

## 3. 힌트 챗봇

- 게임당 질문 10회 (`HINT_LIMIT`). 호출 전에 DB에서 횟수를 차감한다.
- 대상은 아직 못 푼 퍼즐 중 순서가 가장 빠른 것.
- 같은 퍼즐에 질문할 때마다 힌트 공개 단계가 1씩 올라간다 (최대 3).
- 모델에 보내는 것: 역할 지시, 퍼즐 제목, 공개된 힌트, 최근 대화 4쌍, 질문.
- 모델: `OPENAI_MODEL` (기본 `gpt-6-luna`).
- 키가 없거나 호출 실패 또는 빈 응답이면 마지막 공개 힌트를 그대로 답한다. 이때도 횟수는 차감된다.

## 4. REST API

| 메서드 | 경로 | 요청 | 응답 |
|---|---|---|---|
| GET | /api/themes | | `[{id, name, intro, time_limit}]` |
| POST | /api/auth/register | `{username, password, nickname}` | 201, `{access_token, token_type, user}` |
| POST | /api/auth/login | `{username, password}` | `{access_token, token_type, user}` |
| POST | /api/auth/logout 🔒 | | 204 |
| GET | /api/users/me 🔒 | | `{id, username, nickname}` |
| DELETE | /api/users/me 🔒 | `{password}` | 204 |
| POST | /api/games 🔒 | `{theme_id=1}` | 201, 게임 상태 |
| GET | /api/games/{id} 🔒 | | 게임 상태 |
| POST | /api/games/{id}/inspect 🔒 | `{object_key}` | `{key, name, description}` |
| POST | /api/games/{id}/puzzles/{key}/answer 🔒 | `{answer(1~100자)}` | `{correct, message, state}` |
| POST | /api/games/{id}/chat 🔒 | `{message(1~300자)}` | `{question, reply, mode: ai\|offline, hints_left}` |
| GET | /api/rankings?theme_id=1 | | `[{nickname, elapsed_seconds, hints_used}]` |

🔒는 로그인 필요.

게임 상태:

```
{ id, nickname, status, elapsed_seconds, remaining_seconds, hints_left,
  solved_count, total_puzzles,
  theme: {id, name, intro},
  objects: [{key, name, icon, x, y,
             puzzle: null | {key, title, solved, locked, prompt, required_item}}],
  inventory: [{key, name, icon, description}],
  chat: [{question, reply}] }
```

| 코드 | 상황 |
|---|---|
| 401 | 토큰 없음·위조·만료·로그아웃·탈퇴, 로그인 실패 |
| 403 | 필요한 아이템 없이 정답 제출, 탈퇴 시 비밀번호 불일치 |
| 404 | 없는 게임, 테마, 사물, 퍼즐 |
| 409 | 끝난 게임 조작, 이미 푼 퍼즐, 아이디 중복 |
| 422 | 입력 검증 실패 |
| 429 | 질문 횟수 소진 |

오답은 오류가 아니라 200과 `correct: false`다.

## 5. 데이터 모델

| 테이블 | 주요 컬럼 |
|---|---|
| users | **id**(UUID), username(유일), nickname, password_hash, created_at |
| revoked_tokens | **jti**, expires_at |
| themes | id, name, intro, time_limit(초) |
| items | **key**, name, icon, description |
| puzzles | **key**, theme_id, order, title, prompt, answer, required_item, reward_item, success_message, hints(JSON) |
| objects | **key**, theme_id, name, icon, x, y(%), description, puzzle_key |
| game_sessions | **id**(UUID), theme_id, user_id, status, started_at, elapsed, hints_used |
| solved_puzzles | game_id + puzzle_key (유일) |
| inventory | game_id + item_key (유일) |
| chat_logs | game_id, puzzle_key, question, reply |

## 6. 화면

| 화면 | 조건 | 내용 |
|---|---|---|
| 로그인 | 토큰 없음 | 로그인·회원가입 전환, 랭킹 |
| 시작 | 로그인, 게임 없음 | 입장, 로그아웃, 회원탈퇴, 랭킹 |
| 게임 | `playing` | 타이머, 방, 인벤토리, 챗봇, 사물 팝업, 포기, 로그아웃(다시 로그인하면 이어하기) |
| 결과 | `escaped` / `failed` | 결과, 랭킹, 처음으로 |

라우터 없이 Redux의 인증·게임 상태로 화면을 고른다.

## 7. 확장 시 제약

**테마나 방을 늘릴 때**
- 사물·퍼즐·아이템의 `key`가 전체에서 유일해야 한다.
- `seed()`는 테마 1이 있으면 바로 끝난다. 새 테마를 추가해도 기존 DB에는 들어가지 않는다.
- 방(room) 개념이 없다. 테마 하나가 방 하나다.
- 프론트는 `theme_id`를 보내지 않는다 (게임 생성, 랭킹 모두).
- 제목, 제한 시간, 퍼즐 수, 배경, 챗봇 역할, 결과 문구가 코드에 고정돼 있다.

**공개 서비스로 올릴 때**
- 요청 속도 제한이 없다. 비밀번호 대입을 막지 못하고, 새 게임이나 계정을 반복해 만들면 챗봇 비용이 계속 늘 수 있다.
- 토큰을 `localStorage`에 두므로 XSS가 생기면 탈취될 수 있다. 공개 전 HTTPS가 필요하다.
- 정답이 고정이라, 한 번 푼 사람은 몇 초 만에 랭킹에 오를 수 있다.
- SQLite와 마이그레이션 없는 구조다.

**테스트**
- 백엔드 API 테스트만 있다. 프론트 테스트와 AI 응답 경로 테스트는 없다.

## 8. 확장 후보 (미정)

| 후보 | 내용 | 먼저 필요한 것 | 크기 |
|---|---|---|---|
| 서재 그림 배경 | CSS 배경과 이모지를 이미지로 교체 | 이미지 준비 | 소 |
| 힌트 벌점 | 힌트 사용 시 시간 차감 | 규칙 결정 | 소 |
| Docker 구성 | 컨테이너 하나로 실행 | 없음 | 소 |
| 두 번째 방 | 서재 다음 공간 추가 | rooms 설계, 마이그레이션 | 중 |
| 테마 선택 | 시작 화면에서 테마 고르기 | 7장 테마 제약 해결 | 중 |
| 개인 기록 | 내 게임 이력 보기 | 없음 | 소 |

## 9. 새 기능 작성 양식

```
### 기능 이름
- 목적:
- 사용자 동작:
- 규칙:
- API 변경:
- DB 변경:
- 화면 변경:
- 완료 조건 (테스트로 확인할 것):
- 이번에 하지 않는 것:
```
