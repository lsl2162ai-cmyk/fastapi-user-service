"""[ORM 04] 입력 + 조회 — 실무 표준 형태

- sessionmaker(세션 공장) + get_db(Depends) 조합
- 중복 입력 시 IntegrityError → rollback → 409
- query / filter / offset / limit / first / all 로 조회
- response_model + from_attributes 로 ORM 객체를 그대로 반환

API
  POST /users/                  입력 (201, 중복이면 409)
  GET  /users/?skip=0&limit=10  목록
  GET  /users/search?username=  username 검색 (없으면 404)
  GET  /users/{user_id}         1명 (없으면 404)
"""
import os
from typing import List

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/fastapi_db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users2"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(120), unique=True, index=True)


class UserCreate(BaseModel):
    username: str
    email: str


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    # ORM 객체의 속성(user.id ...)을 읽어 응답을 만들 수 있게 함
    model_config = ConfigDict(from_attributes=True)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


Base.metadata.create_all(bind=engine)
app = FastAPI(title="ORM 04 - 입력 + 조회")


@app.post("/users/", response_model=UserOut, status_code=201)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    new_user = User(username=user.username, email=user.email)
    db.add(new_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()  # 실패한 트랜잭션 취소
        raise HTTPException(status_code=409, detail="이미 존재하는 사용자입니다.")
    db.refresh(new_user)
    return new_user  # dict로 바꾸지 않고 ORM 객체 그대로 반환


# 선언 순서 주의: /users/search 를 /users/{user_id} 보다 먼저 선언해야
# "search"가 user_id(int)로 해석되어 422가 나는 것을 막을 수 있다.
@app.get("/users/", response_model=List[UserOut])
def read_users(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return db.query(User).order_by(User.id).offset(skip).limit(limit).all()


@app.get("/users/search", response_model=UserOut)
def search_user(username: str, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(username=username).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.get("/users/{user_id}", response_model=UserOut)
def read_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user
