from decimal import Decimal
import requests
from bs4 import BeautifulSoup


def get_product_price(url):
    """
    Captura o preço do produto a partir da URL
    e retorna como Decimal (pronto para banco de dados).
    """
    response = requests.get(url)

    if response.status_code != 200:
        return None

    soup = BeautifulSoup(response.text, "html.parser")

    price_tag = soup.find("p", class_="price_color")

    if not price_tag:
        return None

    price_text = price_tag.text.strip()

    # Remove símbolos estranhos (£, Â)
    price_text = price_text.replace("£", "").replace("Â", "")

    return Decimal(price_text)


# TESTE
if __name__ == "__main__":
    url = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
    price = get_product_price(url)
    print("Preço numérico:", price)