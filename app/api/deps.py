# app/api/deps.py
from sqlalchemy.orm import Session
from fastapi import Depends

from app.core.database import get_db


def get_db_session(db: Session = Depends(get_db)) -> Session:
    """
    Wrapper para deixar claro nas rotas.
    """
    return db