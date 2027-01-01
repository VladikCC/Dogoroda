from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from time import monotonic
from urllib.parse import parse_qsl, urlsplit

import requests

from ..core import HEADERS, shop_url
from ..matching import matches_search
from ..nextjs import NextSearch
from ..offers import Offer, PartialOffers, save_offers


LIFE_BASE = "https://market.life.by"


LIFE_SEARCH = NextSearch(LIFE_BASE)
DETAIL_POOL = ThreadPoolExecutor(max_workers=4, thread_name_prefix="life-detail")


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
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return False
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
    # Neither the tariff payment nor the index's fullPrice is the OTP price.
    # Bound concurrent requests across searches, not just within one query.
    devices = list(rows.values())
    deadline = monotonic() + 30
    offers = {}
    incomplete = False
    pending = {}
    index = 0
    while index < len(devices) or pending:
        if monotonic() >= deadline:
            for task in pending:
                task.cancel()
            incomplete = True
            break
        while len(pending) < 4 and index < len(devices):
            pending[DETAIL_POOL.submit(life_full_price, base, devices[index])] = index
            index += 1
        done, _ = wait(pending, timeout=max(0, deadline - monotonic()), return_when=FIRST_COMPLETED)
        for task in done:
            position = pending.pop(task)
            offer = task.result()
            if offer is False:
                incomplete = True
            elif offer is not None:
                offers[position] = offer
    ordered = [offers[i] for i in sorted(offers)]
    saved = save_offers("life", base, query, ordered, fuzzy_search, inaccuracy)
    return PartialOffers(saved) if incomplete else saved
