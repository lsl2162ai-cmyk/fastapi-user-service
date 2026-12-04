# 회원 관리 v2 — 계층 분리 리팩터링

[v1](../01_user-crud-v1)의 단일 파일 코드를 **역할별 계층(config / database / schemas / security / crud / services / routers)** 으로 분리한 버전입니다.
기능과 API는 v1과 같고, 구조만 실무형으로 바꿨습니다.

## v1 → v2 변경점
| 항목 | v1 | v2 |
|---|---|---|
| 구조 | `main.py` 한 파일 | 역할별 모듈 분리 |
| DB 연결 | 함수마다 `get_connection()` | `Depends(get_db)`로 요청당 1개 연결 주입 후 자동 종료 |
| 라우팅 | `@app.get` | `APIRouter` (`prefix`, `tags`) + `include_router` |
| 설정 | 코드에 하드코딩 | `config.py` + 환경변수 (`os.getenv`) |
| 응답 | dict | `MessageOut` 응답 모델 |
| 트랜잭션 | - | 중복 가입 시 `conn.rollback()` |
| 문서 | 화면 경로도 `/docs`에 노출 | `include_in_schema=False`로 API만 노출 |

## 계층 구조와 흐름
```
요청 → routers (api_users / pages)
         └→ services   업무 규칙 (중복 가입, 본인 확인, 404 판단)
              └→ crud  SQL 실행만 담당
                   └→ database.get_db  요청마다 연결 열고 닫기
```

```
02_user-crud-v2/
├── main.py               # 앱 생성 + lifespan(init_db) + 라우터 등록
├── app/
│   ├── config.py         # DB 접속 정보 (환경변수)
│   ├── database.py       # get_connection / get_db / init_db
│   ├── schemas.py        # Pydantic 모델
│   ├── security.py       # bcrypt
│   ├── crud.py           # SQL 함수 (conn을 인자로 받음)
│   ├── services.py       # 업무 규칙
│   └── routers/
│       ├── api_users.py  # JSON API  (/api/users)
│       └── pages.py      # HTML 화면 (/, /signup, /users/{id})
└── templates/
```

## 기술 스택
FastAPI · Pydantic v2 · MySQL 8 · PyMySQL · bcrypt · Jinja2

## API
| 기능 | 메서드 | 경로 | 응답 |
|---|---|---|---|
| 회원가입 | POST | `/api/users` | 201 + UserOut (중복 409) |
| 목록 조회 | GET | `/api/users` | List[UserOut] |
| 상세 조회 | GET | `/api/users/{user_id}` | UserOut (없으면 404) |
| 비밀번호 수정 | PUT | `/api/users/{user_id}/password` | MessageOut (401/400) |
| 회원 탈퇴 | DELETE | `/api/users/{user_id}` | MessageOut (401) |

## 실행 방법
```powershell
pip install -r requirements.txt
$env:DB_PASSWORD="본인 MySQL 비밀번호"
uvicorn main:app --reload
```
- 화면: http://127.0.0.1:8000/
- API 문서: http://127.0.0.1:8000/docs

## 배운 점
- **관심사 분리**: SQL(crud)과 규칙(services)을 나누니 API와 화면이 같은 로직을 그대로 재사용할 수 있었습니다.
- **의존성 주입**: `yield` 기반 `get_db`로 에러가 나도 연결이 반드시 닫히고, 테스트 시 DB를 갈아끼우기 쉬운 구조가 됐습니다.
- 다음 단계로 SQL을 직접 쓰는 대신 ORM을 학습했습니다 → [SQLAlchemy ORM](../03_sqlalchemy-orm)
