# FastAPI 백엔드 학습 포트폴리오

FastAPI + MySQL로 **회원 관리 서비스**를 만들면서, 같은 기능을 점점 더 실무에 가까운 구조로 발전시킨 기록입니다.

```
v1 (Raw SQL, 단일 파일)  →  v2 (계층 분리 + 의존성 주입)  →  ORM (SQLAlchemy)
```

## 프로젝트
| # | 프로젝트 | 핵심 키워드 |
|---|---|---|
| 1 | [회원 관리 v1](./01_user-crud-v1) | PyMySQL Raw SQL, bcrypt, Pydantic 검증, Jinja2, PRG 패턴 |
| 2 | [회원 관리 v2](./02_user-crud-v2) | 계층 분리(crud/services/routers), `Depends(get_db)`, APIRouter, 환경변수 설정 |
| 3 | [SQLAlchemy ORM](./03_sqlalchemy-orm) | 모델·세션, `sessionmaker`, 트랜잭션 rollback, 페이징·검색, 상품 CRUD |

## 기술 스택
Python 3.11 · FastAPI · Pydantic v2 · MySQL 8 · PyMySQL · SQLAlchemy 2.0 · bcrypt · Jinja2

## 공통 실행 준비
1. MySQL 8 실행
2. 각 폴더에서 `pip install -r requirements.txt`
3. DB 비밀번호는 코드에 넣지 않고 환경변수로 전달
   ```powershell
   $env:DB_PASSWORD="본인 MySQL 비밀번호"   # v1, v2
   $env:DATABASE_URL="mysql+pymysql://root:비밀번호@localhost:3306/fastapi_db"   # ORM
   ```
4. 각 폴더의 README 참고해 `uvicorn main:app --reload` 실행
