"""[ORM 01-2] 다양한 Column 옵션 (nullable, default, autoincrement, ForeignKey, comment)

실행: (이 폴더에서) python models_example.py
확인: SHOW CREATE TABLE members; / SELECT * FROM members;
"""
import os
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, create_engine
from sqlalchemy.orm import Session, declarative_base

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/fastapi_db")
engine = create_engine(DATABASE_URL)
Base = declarative_base()


class Parent(Base):
    __tablename__ = "parents"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False)


class Member(Base):
    __tablename__ = "members"
    id = Column(Integer, primary_key=True, autoincrement=True, comment="기본 키")
    username = Column(String(50), unique=True, nullable=False, index=True, comment="사용자 이름")
    email = Column(String(120), unique=True, nullable=False, index=True, comment="이메일 주소")
    is_active = Column(Boolean, default=True, comment="활성 상태")
    # datetime.now() 가 아니라 datetime.now (함수 자체) → INSERT 할 때마다 실행됨
    created_at = Column(DateTime, default=datetime.now, comment="생성 시간")
    grade = Column(Float, comment="사용자 등급")
    parent_id = Column(Integer, ForeignKey("parents.id"), comment="부모 ID 참조")


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)

    with Session(engine) as db:
        parent = Parent(name="개발팀")
        db.add(parent)
        db.commit()

        username = f"user_{datetime.now():%H%M%S}"  # 재실행 시 UNIQUE 충돌 방지
        member = Member(username=username, email=f"{username}@example.com", parent_id=parent.id)
        db.add(member)
        db.commit()
        db.refresh(member)

        print("저장된 회원:", member.id, member.username)
        print("- is_active (기본값) :", member.is_active)
        print("- created_at (기본값):", member.created_at)
        print("- grade              :", member.grade)
        print("- parent_id          :", member.parent_id)
