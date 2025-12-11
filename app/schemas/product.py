# app/schemas/product.py
from datetime import datetime
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, HttpUrl


class ProductBase(BaseModel):
    name: str
    url: HttpUrl
    site: Optional[str] = None


class ProductCreate(ProductBase):
    pass


class ProductRead(ProductBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class PriceHistoryPoint(BaseModel):
    price: Decimal
    currency: str
    scraped_at: datetime

    class Config:
        orm_mode = True


class ProductWithHistory(ProductRead):
    history: List[PriceHistoryPoint] = []