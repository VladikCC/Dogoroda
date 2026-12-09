from concurrent.futures import ThreadPoolExecutor
from functools import partial
from urllib.parse import parse_qsl, urlsplit

import requests

from ..core import HEADERS, shop_url
from ..matching import matches_search
from ..nextjs import NextSearch
from ..offers import Offer, save_offers


LIFE_BASE = "https://market.life.by"


LIFE_SEARCH = NextSearch(LIFE_BASE)


def life_page_items(url, *, params=None):
    target = urlsplit(url)
    props = LIFE_SEARCH.page_props(
        target.path, requests.get,
        params=params if params is not None else parse_qsl(target.query),
        headers=HEADERS, timeout=8,
    )
    for section in props.get("content") or []:
        if not isinstance(section, dict):
            continue
        for item in section.get("items") or []:
            if isinstance(item, dict):
                yield item


def life_full_price(base, row):
    url = shop_url(base, row["url"])
    if not url or not url.startswith(base + "/"):
        return None
    try:
        for item in life_page_items(url):
            if item.get("type") != "CatalogProductDetails":
                continue
            for price in item.get("prices") or []:
                if (
                    price.get("type") == "otp"
                    and price.get("active")
                    and not price.get("month")
                    and not price.get("discountForObligations")
                ):
                    return Offer(row["name"], price["priceWithDiscount"], url, row.get("image") or "")
    except requests.RequestException:
        return None
    return None


def parse_life(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        return []
    base = LIFE_BASE
    rows = {}
    for item in life_page_items(base + "/smartsearch-result", params={"q": query}):
        if item.get("type") != "SmartSearchResult":
            continue
        for section in item.get("sections") or []:
            if section.get("name") != "devices":
                continue
            for row in section["items"]:
                if row.get("url") and matches_search(query, row["name"], fuzzy_search, inaccuracy):
                    rows.setdefault(row["url"], row)
    # The search index exposes tariff prices. Check the first result page's
    # matching devices for their separate one-time payment.
    with ThreadPoolExecutor(max_workers=4) as pool:
        offers = list(pool.map(partial(life_full_price, base), list(rows.values())[:12]))
    return save_offers(shop_id="life", base=base, query=query,
                       offers=(offer for offer in offers if offer is not None),
                       fuzzy_search=fuzzy_search, inaccuracy=inaccuracy)
