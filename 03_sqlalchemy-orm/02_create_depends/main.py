"""[ORM 02] 데이터 입력 — Depends + get_db

- get_db 의존성으로 요청마다 Session을 열고(yield) 응답 후 자동으로 닫는다.
- add → commit → refresh 흐름

실행: uvicorn main:app --reload  →  http://127.0.0.1:8000/docs
"""
import os

from fastapi import Depends, FastAPI
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import Session, declarative_base

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/fastapi_db")
engine = create_engine(DATABASE_URL)
Base = declarative_base()


class User(Base):  # SQLAlchemy 모델 = DB 테이블
    __tablename__ = "users1"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(120), unique=True, index=True)


class UserCreate(BaseModel):  # Pydantic 모델 = 요청 데이터 검증
    username: str
    email: str


def get_db():
    db = Session(bind=engine)
    try:
        yield db          # return 이 아니라 yield: 요청 처리 동안 세션을 빌려줌
    finally:
        db.close()        # 에러가 나도 반드시 닫힘


Base.metadata.create_all(bind=engine)
app = FastAPI(title="ORM 02 - Depends + get_db")


@app.get("/")
def read_root():
    return {"message": "Hello user sign up service"}


@app.post("/users/")
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    new_user = User(username=user.username, email=user.email)
    db.add(new_user)      # 세션에 추가
    db.commit()           # DB에 확정 저장
    db.refresh(new_user)  # DB가 만든 id 다시 읽기
    return {"id": new_user.id, "username": new_user.username, "email": new_user.email}
