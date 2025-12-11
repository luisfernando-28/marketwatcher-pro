# backend/worker.Dockerfile

FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copia o código da aplicação (para acessar services, models, etc.)
COPY app ./app

# Comando padrão: rodar o scheduler de scraping
# Se preferir um ciclo único, troque por: python -m app.workers.runner
CMD ["python", "-m", "app.workers.scheduler"]