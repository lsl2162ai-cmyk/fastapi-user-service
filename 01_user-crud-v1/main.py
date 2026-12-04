"""회원 관리 v1 — FastAPI + MySQL(PyMySQL), 단일 파일 구조

- DB   : MySQL + PyMySQL (ORM 없이 SQL 직접 작성, %s 바인딩으로 SQL 인젝션 방지)
- 보안 : 비밀번호는 bcrypt 해시로 저장
- 화면 : Jinja2 템플릿 (templates/)
- API  : /api/users (JSON)

실행: uvicorn main:app --reload
"""

import os
from contextlib import asynccontextmanager
from datetime import datetime
from typing import List

import bcrypt
import pymysql
from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field, ValidationError


# ---------------------------------------------------------------------
# 1. DB 접속 정보 (비밀번호는 환경변수로 분리)
# ---------------------------------------------------------------------
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "fastapi_db"),
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
}


def get_connection():
    return pymysql.connect(**DB_CONFIG)


# ---------------------------------------------------------------------
# 2. DB / user 테이블 생성 (서버 시작 시 자동 실행)
# ---------------------------------------------------------------------
CREATE_USER_TABLE = """
CREATE TABLE IF NOT EXISTS user (
    id          INT          AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(50)  NOT NULL,
    phone       VARCHAR(13)  NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    created_at  DATETIME     DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
)
"""


def init_db():
    # DB가 아직 없을 수 있으므로 database 없이 먼저 접속해서 생성
    config = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    with pymysql.connect(**config) as conn:
        with conn.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} "
                        "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        conn.commit()

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_USER_TABLE)
        conn.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="회원 관리 v1", lifespan=lifespan)
templates = Jinja2Templates(directory="templates")


# ---------------------------------------------------------------------
# 3. 비밀번호 해시 (bcrypt: 단방향 + 매번 다른 salt)
# ---------------------------------------------------------------------
def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# ---------------------------------------------------------------------
# 4. Pydantic 모델 (요청 검증 / 응답 형식)
# ---------------------------------------------------------------------
PHONE_PATTERN = r"^010-\d{4}-\d{4}$"


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50, examples=["홍길동"])
    phone: str = Field(..., pattern=PHONE_PATTERN, examples=["010-1234-5678"])
    password: str = Field(..., min_length=8, max_length=20, examples=["password123"])


class UserOut(BaseModel):
    # password 필드가 없으므로 response_model로 쓰면 응답에서 자동 제외
    id: int
    name: str
    phone: str
    created_at: datetime


class PasswordUpdate(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=20)


class UserDelete(BaseModel):
    password: str


# ---------------------------------------------------------------------
# 5. DB 함수 (SQL 직접 작성)
# ---------------------------------------------------------------------
def db_create_user(name: str, phone: str, hashed_pw: str) -> int:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO user (name, phone, password) VALUES (%s, %s, %s)",
                        (name, phone, hashed_pw))
            new_id = cur.lastrowid
        conn.commit()
    return new_id


def db_get_users() -> list:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, phone, created_at FROM user ORDER BY id DESC")
            return cur.fetchall()


def db_get_user(user_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, phone, created_at FROM user WHERE id = %s", (user_id,))
            return cur.fetchone()


def db_get_password_hash(user_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT password FROM user WHERE id = %s", (user_id,))
            row = cur.fetchone()
    return row["password"] if row else None


def db_update_password(user_id: int, hashed_pw: str) -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE user SET password = %s WHERE id = %s", (hashed_pw, user_id))
        conn.commit()


def db_delete_user(user_id: int) -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM user WHERE id = %s", (user_id,))
        conn.commit()


# ---------------------------------------------------------------------
# 6. 업무 로직 (API와 HTML 화면이 함께 사용)
# ---------------------------------------------------------------------
def signup(data: UserCreate) -> int:
    try:
        return db_create_user(data.name, data.phone, hash_password(data.password))
    except pymysql.err.IntegrityError:  # phone UNIQUE 위반 = 중복 가입
        raise HTTPException(status_code=409, detail="이미 가입된 휴대폰 번호입니다.")


def check_password(user_id: int, password: str) -> None:
    hashed = db_get_password_hash(user_id)
    if hashed is None:
        raise HTTPException(status_code=404, detail="회원을 찾을 수 없습니다.")
    if not verify_password(password, hashed):
        raise HTTPException(status_code=401, detail="비밀번호가 일치하지 않습니다.")


def change_password(user_id: int, current_pw: str, new_pw: str) -> None:
    check_password(user_id, current_pw)
    if current_pw == new_pw:
        raise HTTPException(status_code=400, detail="새 비밀번호가 현재 비밀번호와 같습니다.")
    db_update_password(user_id, hash_password(new_pw))


def withdraw(user_id: int, password: str) -> None:
    check_password(user_id, password)
    db_delete_user(user_id)


# =====================================================================
# 7. JSON API
# =====================================================================
@app.post("/api/users", response_model=UserOut, status_code=201, summary="회원가입")
def api_signup(user: UserCreate):
    new_id = signup(user)
    return db_get_user(new_id)


@app.get("/api/users", response_model=List[UserOut], summary="회원 목록")
def api_get_users():
    return db_get_users()


@app.get("/api/users/{user_id}", response_model=UserOut, summary="회원 상세")
def api_get_user(user_id: int):
    user = db_get_user(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="회원을 찾을 수 없습니다.")
    return user


@app.put("/api/users/{user_id}/password", summary="비밀번호 수정")
def api_change_password(user_id: int, body: PasswordUpdate):
    change_password(user_id, body.current_password, body.new_password)
    return {"message": "비밀번호가 변경되었습니다."}


@app.delete("/api/users/{user_id}", summary="회원 탈퇴")
def api_withdraw(user_id: int, body: UserDelete):
    withdraw(user_id, body.password)
    return {"message": "회원 탈퇴가 완료되었습니다."}


# =====================================================================
# 8. HTML 화면
#   - HTML form은 GET/POST만 가능 → 수정·탈퇴도 POST + 별도 주소 사용
#   - 처리 성공 후 303 Redirect (PRG 패턴: 새로고침 시 중복 전송 방지)
# =====================================================================
MESSAGES = {
    "signup": "회원가입이 완료되었습니다.",
    "deleted": "회원 탈퇴가 완료되었습니다.",
    "password": "비밀번호가 변경되었습니다.",
}

FIELD_ERRORS = {
    "name": "이름은 1~50자로 입력하세요.",
    "phone": "휴대폰 번호는 010-1234-5678 형식으로 입력하세요.",
    "password": "비밀번호는 8~20자로 입력하세요.",
    "new_password": "새 비밀번호는 8~20자로 입력하세요.",
}


def validation_message(e: ValidationError) -> str:
    """Pydantic 검증 에러 → 화면에 보여줄 한글 메시지"""
    field = e.errors()[0]["loc"][0]
    return FIELD_ERRORS.get(field, "입력값을 확인하세요.")


@app.get("/", include_in_schema=False)
def page_index(request: Request, msg: str = ""):
    return templates.TemplateResponse(
        request, "index.html", {"users": db_get_users(), "msg": MESSAGES.get(msg, "")}
    )


@app.get("/signup", include_in_schema=False)
def page_signup_form(request: Request):
    return templates.TemplateResponse(request, "signup.html", {"error": "", "form": {}})


@app.post("/signup", include_in_schema=False)
def page_signup(
    request: Request,
    name: str = Form(...),
    phone: str = Form(...),
    password: str = Form(...),
):
    form = {"name": name, "phone": phone}  # 에러 시 입력값 유지 (비밀번호 제외)
    try:
        signup(UserCreate(name=name, phone=phone, password=password))
    except ValidationError as e:
        return templates.TemplateResponse(
            request, "signup.html", {"error": validation_message(e), "form": form}, status_code=400
        )
    except HTTPException as e:
        return templates.TemplateResponse(
            request, "signup.html", {"error": e.detail, "form": form}, status_code=e.status_code
        )
    return RedirectResponse("/?msg=signup", status_code=303)


def render_detail(request: Request, user_id: int, msg: str = "", error: str = "", status_code: int = 200):
    user = db_get_user(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="회원을 찾을 수 없습니다.")
    return templates.TemplateResponse(
        request, "detail.html", {"user": user, "msg": msg, "error": error}, status_code=status_code
    )


@app.get("/users/{user_id}", include_in_schema=False)
def page_detail(request: Request, user_id: int, msg: str = ""):
    return render_detail(request, user_id, msg=MESSAGES.get(msg, ""))


@app.post("/users/{user_id}/password", include_in_schema=False)
def page_change_password(
    request: Request,
    user_id: int,
    current_password: str = Form(...),
    new_password: str = Form(...),
):
    try:
        body = PasswordUpdate(current_password=current_password, new_password=new_password)
        change_password(user_id, body.current_password, body.new_password)
    except ValidationError as e:
        return render_detail(request, user_id, error=validation_message(e), status_code=400)
    except HTTPException as e:
        if e.status_code == 404:
            raise
        return render_detail(request, user_id, error=e.detail, status_code=e.status_code)
    return RedirectResponse(f"/users/{user_id}?msg=password", status_code=303)


@app.post("/users/{user_id}/delete", include_in_schema=False)
def page_withdraw(request: Request, user_id: int, password: str = Form(...)):
    try:
        withdraw(user_id, password)
    except HTTPException as e:
        if e.status_code == 404:
            raise
        return render_detail(request, user_id, error=e.detail, status_code=e.status_code)
    return RedirectResponse("/?msg=deleted", status_code=303)
