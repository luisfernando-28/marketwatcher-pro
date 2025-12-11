# backend/dashboard.Dockerfile

FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Usa o mesmo requirements.txt do backend
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copia backend + dashboard (para poder acessar o banco e serviços, se precisar)
COPY app ./app
COPY dashboard ./dashboard

# Porta do Streamlit
EXPOSE 8501

# Ajuste o caminho do arquivo principal do Streamlit se for diferente
# Ex.: dashboard/main.py ou dashboard/app.py
CMD ["streamlit", "run", "dashboard/main.py", "--server.port=8501", "--server.address=0.0.0.0"]