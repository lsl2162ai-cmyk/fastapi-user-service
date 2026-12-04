"""DB 연결 / get_db 의존성 / 테이블 생성"""
import pymysql

from app import config


def get_connection(with_db: bool = True):
    return pymysql.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME if with_db else None,  # DB 생성 전에는 None으로 접속
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


def get_db():
    """FastAPI 의존성: 요청마다 연결을 열고, 응답이 끝나면 반드시 닫는다."""
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()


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
    with get_connection(with_db=False) as conn:
        with conn.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS {config.DB_NAME} "
                        "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        conn.commit()

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_USER_TABLE)
        conn.commit()
