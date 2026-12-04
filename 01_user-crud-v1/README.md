# 회원 관리 v1 — FastAPI + MySQL (Raw SQL)

ORM 없이 **PyMySQL로 SQL을 직접 작성**해 만든 회원 관리 서비스입니다.
JSON API(`/api/users`)와 Jinja2 HTML 화면을 **한 파일(`main.py`)** 안에 구현했습니다.

## 기술 스택
| 구분 | 사용 기술 |
|---|---|
| Backend | FastAPI, Pydantic v2 |
| DB | MySQL 8, PyMySQL (DictCursor) |
| 보안 | bcrypt 비밀번호 해시 |
| 화면 | Jinja2 Templates |

## 주요 기능
- 회원가입 (휴대폰 번호 형식 검증, 중복 가입 409 처리)
- 회원 목록 / 상세 조회 (응답에서 비밀번호 제외)
- 비밀번호 수정 (현재 비밀번호 확인 후 변경)
- 회원 탈퇴 (비밀번호 확인 후 삭제)

## 구현 포인트
- **SQL 인젝션 방지**: 모든 쿼리 값을 `%s` 바인딩으로 전달
- **bcrypt 해시**: 단방향 해시 + 매번 다른 salt → 같은 비밀번호도 저장값이 다름
- **응답 모델 분리**: `UserOut`에 password 필드가 없어 `response_model`로 자동 제외
- **업무 로직 재사용**: `signup / check_password / change_password / withdraw` 함수를 API와 HTML 화면이 함께 사용
- **에러 처리**: 404(회원 없음) / 401(비밀번호 불일치) / 409(중복 가입) / 400(같은 비밀번호)
- **PRG 패턴**: HTML 폼 처리 후 `303 Redirect` → 새로고침 시 중복 전송 방지
- **자동 초기화**: `lifespan`에서 서버 시작 시 DB·테이블 자동 생성

## API
| 기능 | 메서드 | 경로 | 성공 응답 |
|---|---|---|---|
| 회원가입 | POST | `/api/users` | 201 + UserOut |
| 목록 조회 | GET | `/api/users` | 200 + List[UserOut] |
| 상세 조회 | GET | `/api/users/{user_id}` | 200 + UserOut (없으면 404) |
| 비밀번호 수정 | PUT | `/api/users/{user_id}/password` | 200 + message |
| 회원 탈퇴 | DELETE | `/api/users/{user_id}` | 200 + message |

## DB 테이블 (`user`)
| 컬럼 | 타입 | 조건 |
|---|---|---|
| id | INT | AUTO_INCREMENT, PK |
| name | VARCHAR(50) | NOT NULL |
| phone | VARCHAR(13) | NOT NULL, UNIQUE |
| password | VARCHAR(255) | NOT NULL (bcrypt 해시) |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP |

## API 테스트 (Swagger UI `/docs`)
예시 데이터로 실제 서버에 요청한 결과입니다.

### 1. 회원가입 — `POST /api/users` → 201 Created
응답에 비밀번호가 포함되지 않습니다.
![회원가입](docs/images/01_signup.png)

### 2. 회원가입 실패 — 휴대폰 형식 오류 → 422
![회원가입 실패](docs/images/02_signup_422.png)

### 3. 회원 목록 — `GET /api/users` → 200 (최신 가입 순)
![회원 목록](docs/images/03_list.png)

### 4. 회원 상세 — `GET /api/users/{user_id}` → 200
![회원 상세](docs/images/04_detail.png)

### 5. 비밀번호 수정 — `PUT /api/users/{user_id}/password` → 200
![비밀번호 수정](docs/images/05_password.png)

### 6. 회원 탈퇴 — `DELETE /api/users/{user_id}` → 200
![회원 탈퇴](docs/images/06_withdraw.png)

## 실행 방법
```powershell
pip install -r requirements.txt
$env:DB_PASSWORD="본인 MySQL 비밀번호"
uvicorn main:app --reload
```
- 화면: http://127.0.0.1:8000/
- API 문서: http://127.0.0.1:8000/docs

## 폴더 구조
```
01_user-crud-v1/
├── main.py          # 설정·DB·모델·로직·API·화면 전부
├── requirements.txt
├── sql/schema.sql   # 테이블 생성 / 확인용 SQL
└── templates/       # base / index / signup / detail
```

## 배운 점 / 한계
- SQL을 직접 쓰면서 커넥션·커서·commit 흐름을 이해할 수 있었습니다.
- 반면 한 파일에 모든 역할이 섞여 있어 기능이 늘수록 유지보수가 어렵고, 함수마다 DB 연결을 새로 엽니다.
  → [v2](../02_user-crud-v2)에서 **계층 분리 + `Depends(get_db)`**로 개선했습니다.
