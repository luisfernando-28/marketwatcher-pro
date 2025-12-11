# app/models/__init__.py
from app.core.database import Base  # noqa

from app.models.user import User  # noqa
from app.models.product import Product  # noqa
from app.models.price_history import PriceHistory  # noqa
from app.models.alert import Alert  # noqa