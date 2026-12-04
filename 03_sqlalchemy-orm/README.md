# SQLAlchemy ORM 기초 — FastAPI + MySQL

SQL을 직접 쓰던 [v1](../01_user-crud-v1)/[v2](../02_user-crud-v2)와 달리, **파이썬 클래스로 테이블을 정의하고 객체로 DB를 다루는 ORM** 방식을 단계별로 실습했습니다.

## 기술 스택
FastAPI · SQLAlchemy 2.0 · Pydantic v2 · MySQL 8 · PyMySQL

## 단계별 구성
| 단계 | 폴더 | 핵심 내용 |
|---|---|---|
| 01 | `01_model_create_all` | `create_engine`, `declarative_base`, 모델 정의, `create_all` |
| 01-2 | `01_model_create_all/models_example.py` | Column 옵션 (`nullable`, `default`, `ForeignKey`, `comment`), 기본값 동작 확인 |
| 02 | `02_create_depends` | `Session` + `yield` 기반 `get_db` 의존성, `add → commit → refresh` |
| 03 | `03_create_sessionmaker` | `sessionmaker` 세션 공장, `autoflush` True/False 차이 비교 API |
| 04 | `04_read_users` | **실무 표준**: `sessionmaker + Depends`, `IntegrityError → rollback → 409`, `offset/limit` 페이징, `from_attributes` |
| 05 | `05_practice_products` | **종합 과제**: 상품 CRUD + `LIKE` 부분 검색 + 입력 검증 |

## 구현 포인트
- **ORM 객체 그대로 반환**: `model_config = ConfigDict(from_attributes=True)` 로 dict 변환 없이 `response_model` 적용
- **트랜잭션 처리**: 중복(UNIQUE) 위반 시 `db.rollback()` 후 409 응답
- **라우트 선언 순서**: `/users/search`를 `/users/{user_id}`보다 먼저 선언해야 `"search"`가 int로 파싱되어 422가 나는 문제를 피할 수 있음
- **`default=datetime.now` vs `datetime.now()`**: 함수 자체를 넘겨야 INSERT마다 현재 시각이 들어감
- **`create_all`의 한계**: 이미 있는 테이블에는 새 컬럼을 추가하지 않음 → `ALTER TABLE` 또는 Alembic 마이그레이션 필요 (05 과제 4)

## 세션 관리 방식 비교
| 방식 | 장점 | 단점 |
|---|---|---|
| 02 `Depends(get_db)` | 요청마다 자동으로 열고 닫음, 예외에도 안전 | - |
| 03 함수 안에서 `SessionLocal()` | 흐름이 직관적 | `close()` 누락 위험 → `try/finally` 필수 |
| 04 `sessionmaker` + `Depends` | 설정 재사용 + 자동 정리 (실무 표준) | - |

## 05 상품 관리 API
| 메서드 | 경로 | 설명 |
|---|---|---|
| POST | `/products/` | 상품 등록 (name 1~100자, price ≥ 0) → 201 |
| GET | `/products/?skip=&limit=` | 목록 (페이징) |
| GET | `/products/search?name=키보드` | 이름 부분 검색 |
| GET | `/products/{product_id}` | 단건 조회 (없으면 404) |

## 실행 방법
```powershell
pip install -r requirements.txt
# MySQL에서 sql/setup.sql 실행 (DB 생성)
$env:DATABASE_URL="mysql+pymysql://root:비밀번호@localhost:3306/fastapi_db"
cd 04_read_users
uvicorn main:app --reload
```
→ http://127.0.0.1:8000/docs 에서 테스트
