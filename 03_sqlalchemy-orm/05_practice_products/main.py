"""[ORM 05] 종합 과제 — 상품(Product) 관리 API

API
  POST /products/               입력 → 201 + ProductOut
  GET  /products/?skip=&limit=  목록
  GET  /products/search?name=   이름 부분 검색 (LIKE)
  GET  /products/{product_id}   1개 (없으면 404)
"""
import os
from datetime import datetime
from typing import List

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Boolean, Column, DateTime, Integer, String, create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost:3306/fastapi_db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autoflush=False, bind=engine)
Base = declarative_base()


class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    price = Column(Integer, nullable=False)
    is_sold_out = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)


class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: int = Field(..., ge=0)
    is_sold_out: bool = False


class ProductOut(BaseModel):
    id: int
    name: str
    price: int
    is_sold_out: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


Base.metadata.create_all(bind=engine)
app = FastAPI(title="ORM 05 - 상품 관리")


@app.post("/products/", response_model=ProductOut, status_code=201)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    new_product = Product(**product.model_dump())  # Pydantic 값을 그대로 ORM 모델에
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product


@app.get("/products/", response_model=List[ProductOut])
def read_products(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return db.query(Product).order_by(Product.id).offset(skip).limit(limit).all()


@app.get("/products/search", response_model=List[ProductOut])  # {product_id} 보다 먼저 선언
def search_products(name: str, db: Session = Depends(get_db)):
    return db.query(Product).filter(Product.name.like(f"%{name}%")).all()


@app.get("/products/{product_id}", response_model=ProductOut)
def read_product(product_id: int, db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


# ---------------------------------------------------------------------
# 과제 4: 모델에 stock = Column(Integer, default=0) 추가 후 재시작하면?
#   - 테이블에 stock 컬럼이 생기지 않는다.
#   - /products/ 호출 시 500 에러 (Unknown column 'products.stock')
#   - 이유: create_all 은 "없는 테이블"만 만들고, 기존 테이블 구조는 변경하지 않는다.
#   - 해결: ALTER TABLE products ADD COLUMN stock INT DEFAULT 0;
#           (실무에서는 Alembic 같은 마이그레이션 도구 사용)
# ---------------------------------------------------------------------
