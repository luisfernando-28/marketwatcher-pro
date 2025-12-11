# app/api/v1/__init__.py
from fastapi import APIRouter

from app.api.v1 import health, products, alerts

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(products.router)
api_router.include_router(alerts.router)