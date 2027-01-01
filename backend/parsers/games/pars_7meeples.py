import re
from threading import Lock
from time import monotonic

from bs4 import BeautifulSoup, SoupStrainer
import requests

from database.db_config import save_products
from ..core import HEADERS, normalize_byn_price, price_facts, shop_url
from ..matching import matches_search


BASE = "https://7meeples.by/"


_catalog = ()
_expires = 0
_lock = Lock()


def load_catalog():
    response = requests.get(BASE, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml", parse_only=SoupStrainer("div", id="allrecords"))
    products = []
    # The hidden detail dialog repeats the same product without its thumbnail.
    for card in soup.select(".js-product[data-product-lid]:not(.t776__product-full)"):
        title_element = card.select_one(".js-product-name")
        price_element = card.select_one(".js-product-price")
        if title_element is None or price_element is None:
            continue
        title = title_element.get_text(" ", strip=True)
        if not title:
            continue

        raw = price_element.get_text(" ", strip=True)
        price = normalize_byn_price(raw)
        block = card.find_parent(id=re.compile(r"^rec\d+$"))
        if price is None or block is None:
            continue
        product_id = card["data-product-lid"]
        block_id = block["id"].removeprefix("rec")
        image = card.select_one("img.js-product-img")
        products.append(dict(
            shop_product_id=f"{block_id}-{product_id}",
            title=title,
            price=price,
            facts=price_facts(raw) or None,
            product_url=f"{BASE}#!/tproduct/{block_id}-{product_id}",
            img_url=shop_url(BASE, image.get("data-original") or image.get("src") or "") if image else None,
            shop_name="7meeples",
            currency="BYN",
        ))
    return tuple(products)


def parse_7meeples(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[7meeples] Название товара не может быть пустым")

    global _catalog, _expires
    # All queries use the same multi-megabyte storefront. Cache only the
    # parsed public products, not HTML or query-specific matching results.
    with _lock:
        if monotonic() >= _expires:
            _catalog = load_catalog()
            _expires = monotonic() + 60
        catalog = _catalog
    return save_products([row for row in catalog
                          if matches_search(query, row["title"], fuzzy_search, inaccuracy)])
