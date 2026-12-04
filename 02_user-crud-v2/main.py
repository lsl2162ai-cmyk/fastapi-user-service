"""회원 관리 v2 — 계층 분리 구조 (config / database / schemas / security / crud / services / routers)

실행: (이 폴더에서) uvicorn main:app --reload
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db
from app.routers import api_users, pages


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # 서버 시작 시 DB·테이블 생성
    yield


app = FastAPI(title="회원 관리 v2", lifespan=lifespan)
app.include_router(api_users.router)
app.include_router(pages.router)
