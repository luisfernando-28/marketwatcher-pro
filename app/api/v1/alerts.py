# app/api/v1/alerts.py
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db_session
from app import models, schemas

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.post(
    "/",
    response_model=schemas.AlertRead,
    status_code=status.HTTP_201_CREATED,
)
def create_alert(
    alert_in: schemas.AlertCreate,
    db: Session = Depends(get_db_session),
):
    # Verifica se produto existe
    product = db.query(models.Product).filter_by(id=alert_in.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")

    alert = models.Alert(
        product_id=alert_in.product_id,
        target_price=alert_in.target_price,
        is_active=alert_in.is_active,
        user_id=None,  # auth virá depois
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return alert


@router.get("/", response_model=List[schemas.AlertRead])
def list_alerts(db: Session = Depends(get_db_session)):
    alerts = db.query(models.Alert).order_by(models.Alert.id).all()
    return alerts