from app.core.database import engine, Base
from app import models  # importa os models para registrarem no Base

def init_db():
    print("🔧 Criando tabelas no PostgreSQL...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tabelas criadas com sucesso!")

if __name__ == "__main__":
    init_db()