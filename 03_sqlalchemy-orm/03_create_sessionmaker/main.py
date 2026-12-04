"""[ORM 03] 데이터 입력 — sessionmaker

- sessionmaker 로 세션 공장(SessionLocal)을 만들고, 함수 안에서 직접 생성·종료한다.
- autoflush 옵션 차이를 /autoflush-test 로 직접 확인한다.

실행: uvicorn main:app --reload  →  http://127.0.0.1:8000/docs
"""
import os

from fastapi import FastAPI
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/fastapi_db")
engine = create_engine(DATABASE_URL)

# autocommit=False : 직접 commit() 해야 저장 (SQLAlchemy 2.0은 False만 가능)
# autoflush=False  : 쿼리 전에 자동 flush 하지 않음
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users3"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(120), unique=True, index=True)


class UserCreate(BaseModel):
    username: str
    email: str


Base.metadata.create_all(bind=engine)
app = FastAPI(title="ORM 03 - sessionmaker")


@app.post("/users/")
def create_user(user: UserCreate):
    db = SessionLocal()
    try:
        db_user = User(username=user.username, email=user.email)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return {"id": db_user.id, "username": db_user.username, "email": db_user.email}
    finally:
        # 직접 닫는 방식은 예외(중복 등) 시 close가 누락되기 쉬움 → try/finally 필수
        # 이 번거로움 때문에 실무에서는 get_db + Depends 방식(ORM 04)을 사용
        db.close()


@app.get("/autoflush-test")
def autoflush_test():
    result = {}
    for autoflush in (True, False):
        db = sessionmaker(autoflush=autoflush, bind=engine)()
        try:
            db.add(User(username="__autoflush_test__", email="test@example.com"))  # commit 안 함
            found = db.query(User).filter_by(username="__autoflush_test__").first()
            result[f"autoflush={autoflush}"] = "commit 전에 조회됨" if found else "commit 전에 조회 안 됨"
            db.rollback()  # 저장하지 않고 취소
        finally:
            db.close()
    return result
