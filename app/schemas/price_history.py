from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


class PriceHistoryPoint(BaseModel):
    id: int
    product_id: int
    price: Decimal
    currency: Optional[str] = None

    # compatível com os dois nomes
    scraped_at: Optional[datetime] = None
    captured_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
    