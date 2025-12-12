# app/services/scraping_service.py
from __future__ import annotations

from decimal import Decimal
from typing import Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app import models


class ScrapingError(Exception):
    """Erro genérico de scraping."""


# ===============================
# CONFIGURAÇÃO DE HEADERS HTTP
# ===============================
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}


def fetch_html(url: str, timeout: int = 10) -> str:
    """
    Faz um GET na URL usando headers de navegador real
    e retorna o HTML como string.
    Lança ScrapingError se algo der errado.
    """
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
        return resp.text
    except Exception as e:  # noqa: BLE001
        raise ScrapingError(f"Erro ao buscar URL {url}: {e}") from e


# ---------------------------
# PARSERS ESPECÍFICOS POR SITE
# ---------------------------


def parse_books_toscrape_price(html: str) -> tuple[Decimal, str]:
    """
    Parser específico para páginas do site books.toscrape.com.

    Busca o elemento <p class="price_color">£51.77</p>
    e retorna (price, currency).
    """
    soup = BeautifulSoup(html, "html.parser")
    price_tag = soup.select_one("p.price_color")
    if not price_tag:
        raise ScrapingError("Elemento de preço não encontrado na página.")

    price_text = price_tag.get_text(strip=True)

    # Normaliza possíveis caracteres estranhos (ex: 'Â£51.77')
    price_text = price_text.replace("\u00a0", "").replace("Â", "").strip()

    # Extrai símbolo e número
    currency_symbol = price_text[0]  # £
    number_part = price_text[1:]     # 51.77

    # Remove qualquer coisa que não seja dígito/ponto/vírgula
    number_part = "".join(ch for ch in number_part if ch.isdigit() or ch in ".,")
    number_part = number_part.replace(",", ".").strip()

    try:
        price = Decimal(number_part)
    except Exception as e:  # noqa: BLE001
        raise ScrapingError(
            f"Não foi possível converter '{price_text}' em número (extraído: '{number_part}'): {e}"
        ) from e

    currency = "GBP" if currency_symbol == "£" else "UNKNOWN"
    return price, currency


def scrape_product_price(product: models.Product) -> tuple[Decimal, str]:
    """
    Decide qual parser usar com base no domínio da URL do produto.
    Por enquanto implementamos apenas books.toscrape.com como exemplo.
    """
    parsed = urlparse(product.url)
    domain = parsed.netloc

    html = fetch_html(product.url)

    if "books.toscrape.com" in domain:
        return parse_books_toscrape_price(html)

    # Aqui você pode adicionar mais parsers para outros sites no futuro:
    # elif "kabum.com.br" in domain:
    #     return parse_kabum_price(html)
    # elif "magazineluiza.com.br" in domain:
    #     return parse_magalu_price(html)

    raise ScrapingError(f"Não há parser implementado para o domínio: {domain}")


# ---------------------------
# GRAVAÇÃO EM BANCO
# ---------------------------


def save_price_history_entry(
    db: Session,
    product: models.Product,
    price: Decimal,
    currency: str,
) -> models.PriceHistory:
    """
    Cria e persiste uma nova entrada de PriceHistory para o produto.
    """
    history_entry = models.PriceHistory(
        product_id=product.id,
        price=price,
        currency=currency,
    )
    db.add(history_entry)
    db.commit()
    db.refresh(history_entry)
    return history_entry


def scrape_and_record_single_product(
    db: Session,
    product: models.Product,
) -> Optional[models.PriceHistory]:
    """
    Executa o scraping de UM produto e grava o histórico no banco.
    Se não conseguir extrair preço, retorna None.
    """
    try:
        price, currency = scrape_product_price(product)
    except ScrapingError as e:
        # Em projeto real você pode logar esse erro em vez de print
        print(f"[SCRAPER] Falha ao coletar {product.id} - {product.name}: {e}")
        return None

    history_entry = save_price_history_entry(db, product, price, currency)
    print(
        f"[SCRAPER] Produto {product.id} - {product.name} | "
        f"Preço: {history_entry.price} {history_entry.currency}"
    )
    return history_entry


def scrape_and_record_all_products(db: Session) -> int:
    """
    Executa scraping para TODOS os produtos cadastrados e grava histórico.

    Retorna quantos produtos tiveram preço registrado com sucesso.
    """
    products = db.query(models.Product).order_by(models.Product.id).all()
    if not products:
        print("[SCRAPER] Nenhum produto cadastrado para monitorar.")
        return 0

    success_count = 0
    for product in products:
        result = scrape_and_record_single_product(db, product)
        if result is not None:
            success_count += 1

    print(
        f"[SCRAPER] Ciclo concluído. "
        f"{success_count}/{len(products)} produtos atualizados."
    )
    return success_count


# ---------------------------
# ENTRYPOINT DE LINHA DE COMANDO
# ---------------------------


def run_scraping_cycle() -> None:
    """
    Função de alto nível: abre sessão de banco e roda o scraping
    para todos os produtos. Pode ser chamada por um worker, CRON, etc.
    """
    with SessionLocal() as db:
        scrape_and_record_all_products(db)


if __name__ == "__main__":
    # Permite rodar: python -m app.services.scraping_service
    run_scraping_cycle()