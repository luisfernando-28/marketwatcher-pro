from app.core.database import SessionLocal
from app import models

with SessionLocal() as db:
    deleted = db.query(models.Product).delete()
    db.commit()

print(f"{deleted} produtos removidos do banco.")