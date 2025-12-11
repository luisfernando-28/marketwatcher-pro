# app/workers/runner.py
"""
Worker simples para rodar um ciclo completo de scraping.

Uso:
    python -m app.workers.runner
"""

from app.services.scraping_service import run_scraping_cycle


def main():
    print("[WORKER] Iniciando ciclo de scraping...")
    run_scraping_cycle()
    print("[WORKER] Ciclo de scraping finalizado.")


if __name__ == "__main__":
    main()