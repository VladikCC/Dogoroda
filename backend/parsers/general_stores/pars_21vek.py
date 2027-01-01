import requests

from database.db_config import init_db
from parsers.core import HEADERS, normalize_byn_price
from parsers.facts import names, product_facts
from parsers.offers import Offer, save_offers


BASE = "https://21vek.by"
SEARCH_URL = "https://gate.21vek.by/search-composer/api/v3/products"


def parse_21vek(search_name: str, fuzzy_search: bool = True, inaccuracy: int = 10):
    query = search_name.strip()
    if not query:
        raise ValueError("[21vek] Название товара не может быть пустым")

    response = requests.post(
        SEARCH_URL,
        json={
            "query": query, "order": "default", "page": 1, "limit": 60,
            "mode": "desktop", "searchId": "", "filters": [],
        },
        headers={
            **HEADERS, "Accept": "application/json",
            "Origin": "https://www.21vek.by", "Referer": "https://www.21vek.by/",
        },
        timeout=10,
    )
    response.raise_for_status()
    offers = []
    products = response.json().get("products") or []
    for row in products:
        product_id = row.get("id") or row.get("productId")
        name = row.get("name")
        link = row.get("link") or row.get("url") or row.get("productUrl")
        if product_id is None or not name or not link:
            continue
        sale = row.get("salePrice")
        price = sale if normalize_byn_price(str(sale)) else row.get("price")
        image = row.get("image") or row.get("imageUrl") or ""
        facts = product_facts(brand=row.get("producerName"), categories=names(row.get("categories")),
                              pack_count=row.get("packSize"))
        offers.append(Offer(name, price, link, image, product_id, facts))
    # Keep the canonical links used for products already saved by this parser.
    return save_offers("21vek", BASE, query, offers, fuzzy_search, inaccuracy)


if __name__ == "__main__":
    init_db()
    products = parse_21vek(input("name: "))
    print(f"[21vek] Saved to database: {len(products)} products")
