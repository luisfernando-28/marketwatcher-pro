from apscheduler.schedulers.background import BackgroundScheduler

from app.core.database import SessionLocal
from app.services.scraping_service import scrape_and_record_all_products


scheduler = BackgroundScheduler()


def run_scrape_cycle() -> None:
    # abre sessão, roda scraping e fecha
    with SessionLocal() as db:
        scrape_and_record_all_products(db)


def start_scheduler() -> None:
    # roda a cada 10 minutos (você pode mudar depois)
    scheduler.add_job(
        run_scrape_cycle,
        "interval",
        minutes=10,
        id="scrape_cycle",
        replace_existing=True,
    )
    scheduler.start()