# app/api/v1/health.py
from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health", summary="Health check da API")
def health_check():
    return {"status": "ok"}