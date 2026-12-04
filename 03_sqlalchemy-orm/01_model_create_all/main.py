"""[ORM 01] 모델 정의 + create_all

- create_engine 으로 MySQL 연결
- 파이썬 클래스(모델)로 users 테이블 정의
- Base.metadata.create_all() 로 테이블 자동 생성 (이미 있으면 아무것도 안 함)

실행: (이 폴더에서) uvicorn main:app --reload
확인: SHOW CREATE TABLE users;
"""
import os

from fastapi import FastAPI
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base

# 형식: mysql+pymysql://계정:비밀번호@호스트:포트/DB이름
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/fastapi_db")
engine = create_engine(DATABASE_URL)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)  # MySQL은 String 길이 필수
    email = Column(String(120), unique=True, index=True)


Base.metadata.create_all(bind=engine)

app = FastAPI(title="ORM 01 - 모델 정의 + create_all")


@app.get("/")
def read_root():
    return {"message": "Hello, World!"}
