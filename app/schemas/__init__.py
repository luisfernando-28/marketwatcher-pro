# app/schemas/__init__.py
from app.schemas.user import UserCreate, UserRead  # noqa
from app.schemas.product import (
    ProductCreate,
    ProductRead,
    ProductWithHistory,
    PriceHistoryPoint,
)  # noqa
from app.schemas.alert import AlertCreate, AlertRead  # noqa