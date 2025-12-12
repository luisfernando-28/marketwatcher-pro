from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session
from app.services.scraping_service import (
    scrape_product_price,
    save_price_history_entry,
    ScrapingError,
)
from app import models, schemas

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


@router.get("/{product_id}/history", response_model=schemas.ProductWithHistory)
def get_product_history(product_id: int, db: Session = Depends(get_db_session)):
    product = db.query(models.Product).filter_by(id=product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    # Escolhe a coluna de data existente no model
    if hasattr(models.PriceHistory, "scraped_at"):
        order_col = models.PriceHistory.scraped_at
    elif hasattr(models.PriceHistory, "captured_at"):
        order_col = models.PriceHistory.captured_at
    elif hasattr(models.PriceHistory, "created_at"):
        order_col = models.PriceHistory.created_at
    else:
        order_col = None

    q = db.query(models.PriceHistory).filter_by(product_id=product_id)
    if order_col is not None:
        q = q.order_by(order_col.asc())

    history = q.all()

    return schemas.ProductWithHistory(
        id=product.id,
        name=product.name,
        url=product.url,
        site=product.site,
        created_at=product.created_at,
        history=history,
    )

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

    history = (
        db.query(models.PriceHistory)
        .filter_by(product_id=product_id)
        .order_by(models.PriceHistory.captured_at.asc())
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


@router.post(
    "/{product_id}/capture-price",
    response_model=schemas.PriceHistoryPoint,
    status_code=status.HTTP_201_CREATED,
)
def capture_price(product_id: int, db: Session = Depends(get_db_session)):
    """
    Captura o preço atual do produto via scraping e salva no histórico.
    """
    product = db.query(models.Product).filter_by(id=product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    # 1) Scraping do preço (retorna price e currency)
    try:
        price, currency = scrape_product_price(product)
    except ScrapingError as e:
        raise HTTPException(status_code=400, detail=f"Erro ao capturar preço: {e}")

    # 2) Salvar no histórico (usa a função pronta do service)
    point = save_price_history_entry(db, product, price, currency)

    return point