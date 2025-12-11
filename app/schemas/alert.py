# app/schemas/alert.py
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class AlertBase(BaseModel):
    product_id: int
    target_price: Decimal
    is_active: bool = True


class AlertCreate(AlertBase):
    pass


class AlertRead(AlertBase):
    id: int
    user_id: Optional[int] = None
    created_at: datetime
    triggered_at: Optional[datetime] = None

    class Config:
        orm_mode = True