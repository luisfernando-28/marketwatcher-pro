# app/api/v1/products.py
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session
from app import models
from app import schemas

router = APIRouter(prefix="/products", tags=["products"])


@router.post(
    "/",
    response_model=schemas.ProductRead,
    status_code=status.HTTP_201_CREATED,
)
def create_product(
    product_in: schemas.ProductCreate,
    db: Session = Depends(get_db_session),
):
    product = models.Product(
        name=product_in.name,
        url=str(product_in.url),
        site=product_in.site,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/", response_model=List[schemas.ProductRead])
def list_products(db: Session = Depends(get_db_session)):
    products = db.query(models.Product).order_by(models.Product.id).all()
    return products


@router.get("/{product_id}", response_model=schemas.ProductRead)
def get_product(product_id: int, db: Session = Depends(get_db_session)):
    product = db.query(models.Product).filter_by(id=product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return product


@router.get("/{product_id}/history", response_model=schemas.ProductWithHistory)
def get_product_history(product_id: int, db: Session = Depends(get_db_session)):
    product = db.query(models.Product).filter_by(id=product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    # Ordena histórico por data
    history = (
        db.query(models.PriceHistory)
        .filter_by(product_id=product_id)
        .order_by(models.PriceHistory.scraped_at.asc())
        .all()
    )

    return schemas.ProductWithHistory(
        id=product.id,
        name=product.name,
        url=product.url,
        site=product.site,
        created_at=product.created_at,
        history=history,
    )