import re
import time

import requests
from parsers.facts import product_facts

from database.db_config import init_db
from parsers.core import HEADERS
from parsers.offers import Offer, PartialOffers, save_offers
from grouping.normalize import COLORS


BASE = "https://catalog.onliner.by"
SEARCH_URL = BASE + "/sdapi/catalog.api/search/products"


def parse_onliner(search_name: str, fuzzy_search: bool = True, inaccuracy: int = 10):
    query = search_name.strip()
    if not query:
        raise ValueError("[Onliner] Название товара не может быть пустым")

    rows = catalog_rows(query)
    offers = []
    for row in rows:
        price = (row.get("prices") or {}).get("price_min") or {}
        title = row.get("extended_name") or row.get("full_name") or row.get("name")
        url = row.get("html_url")
        if price.get("currency") != "BYN" or not title or not url:
            continue
        image = (row.get("images") or {}).get("header") or ""
        attrs = {}
        description = row.get("description") or ""
        if isinstance(description, str):
            for name, key in (("ОЗУ", "ram"), ("память", "storage")):
                if match := re.search(rf"\b{name}\s+(\d+)\s*ГБ\b", description, re.I):
                    attrs[key] = match[1]
        color = {"ffffff": "white", "000000": "black", "808080": "gray"}.get(row.get("color_code"))
        # A display swatch can be white even for a transparent case.
        if isinstance(description, str) and (match := re.search(r'\bцвета?:\s*([^,;]+)', description, re.I)):
            name = match[1].strip().lower().replace('ё', 'е')
            color = COLORS.get(name, name)
        if color:
            attrs["color"] = color
        category = (row.get("schema") or {}).get("name")
        facts = product_facts(brand=(row.get("manufacturer") or {}).get("name"),
                              categories=[category] if category else [], attributes=attrs,
                              price_kind="catalog_min")
        offers.append(Offer(title, price.get("amount"), url, image, row.get("id"), facts))

    saved = save_offers("onliner", BASE, query, offers, fuzzy_search, inaccuracy)
    return PartialOffers(saved) if isinstance(rows, PartialOffers) else saved


def catalog_rows(query):
    rows = {}
    params = {"query": query}
    started = time.monotonic()
    for attempt in range(11):
        if time.monotonic() - started > 18:
            break
        try:
            response = requests.get(
                SEARCH_URL, params=params,
                headers={**HEADERS, "Accept": "application/json"}, timeout=10,
            )
            response.raise_for_status()
            payload = response.json()
            page = payload.get("page") or {}
            current = params.get("page", 1)
            if page.get("current", current) != current:
                break
            before = len(rows)
            for row in payload.get("products") or []:
                key = row.get("html_url")
                if key:
                    rows[(key, row.get("id"))] = row
            if attempt and len(rows) == before:
                break
            if current >= page.get("last", 1):
                if (payload.get("total") or 0) > len(rows):
                    break
                return list(rows.values())
            # The initial preview has ten results. Restart with larger pages
            # for long lists so switching limits cannot skip items 11–100.
            if not attempt and page["last"] > 2:
                params = {"query": query, "limit": 100, "page": 1}
            else:
                params = {**params, "page": current + 1}
        except (requests.RequestException, ValueError, TypeError, AttributeError):
            if not attempt:
                raise
            break
    return PartialOffers(rows.values())


if __name__ == "__main__":
    init_db()
    products = parse_onliner(input("name: "))
    print(f"[Onliner] Saved to database: {len(products)} products")
