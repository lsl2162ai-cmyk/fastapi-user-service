"""DB 접속 정보 — 비밀번호 같은 설정값은 코드와 분리(환경변수)"""
import os

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))  # 환경변수는 문자열이므로 int 변환
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "fastapi_db")
