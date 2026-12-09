import requests

from database.db_config import init_db
from parsers.core import HEADERS
from parsers.offers import Offer, save_offers


BASE = "https://catalog.onliner.by"
SEARCH_URL = BASE + "/sdapi/catalog.api/search/products"


def parse_onliner(search_name: str, fuzzy_search: bool = True, inaccuracy: int = 10):
    query = search_name.strip()
    if not query:
        raise ValueError("[Onliner] Название товара не может быть пустым")

    response = requests.get(
        SEARCH_URL, params={"query": query},
        headers={**HEADERS, "Accept": "application/json"}, timeout=10,
    )
    response.raise_for_status()
    offers = []
    for row in response.json().get("products") or []:
        price = (row.get("prices") or {}).get("price_min") or {}
        title = row.get("extended_name") or row.get("full_name") or row.get("name")
        url = row.get("html_url")
        if price.get("currency") != "BYN" or not title or not url:
            continue
        image = (row.get("images") or {}).get("header") or ""
        offers.append(Offer(title, price.get("amount"), url, image, row.get("id")))

    return save_offers("onliner", BASE, query, offers, fuzzy_search, inaccuracy)


if __name__ == "__main__":
    init_db()
    products = parse_onliner(input("name: "))
    print(f"[Onliner] Saved to database: {len(products)} products")
