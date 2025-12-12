# app/main.py
from fastapi import FastAPI

from app.core.config import get_settings
from app.core.database import Base, engine
from app.api.v1 import api_router
from app import models  # noqa: F401  (garante que models sejam importados)
from app.workers.scheduler import start_scheduler


settings = get_settings()

# Cria as tabelas automaticamente em ambiente de dev
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="0.1.0",
)

app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["root"])
def read_root():
    return {"message": "MarketWatcher Pro API – veja /docs para a documentação."}