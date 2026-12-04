-- SQLAlchemy는 DB(스키마)는 만들어 주지 않으므로 실습 전에 먼저 생성
CREATE DATABASE IF NOT EXISTS fastapi_db
    DEFAULT CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE fastapi_db;

-- 확인용
SHOW TABLES;
-- SHOW CREATE TABLE users;     -- 01
-- SHOW CREATE TABLE members;   -- 01-2
-- SELECT * FROM users1;        -- 02
-- SELECT * FROM users3;        -- 03
-- SELECT * FROM users2;        -- 04
-- SELECT * FROM products;      -- 05

-- 05 과제 4: 기존 데이터를 유지하면서 컬럼 추가
-- ALTER TABLE products ADD COLUMN stock INT DEFAULT 0;

-- 초기화
-- DROP TABLE IF EXISTS members, parents, users, users1, users2, users3, products;
