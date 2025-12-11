from app.core.database import SessionLocal
from app import models

def main():
    with SessionLocal() as db:
        products = db.query(models.Product).all()
        print(f"Total de produtos: {len(products)}")
        for p in products:
            print(p.id, p.name, p.url)

if __name__ == "__main__":
    main()