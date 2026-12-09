from concurrent.futures import ThreadPoolExecutor
from functools import partial
from threading import Lock
from time import monotonic
from urllib.parse import quote

from ..offers import Offer, get_json, parse_offer_feed


BASE = "https://www.stylegold.by"
API = "https://admin.stylegold.by/api/v1"
JSON_HEADERS = {"Accept": "application/json"}
CATALOG_TTL = 180
_catalog_lock = Lock()
_catalog = ()
_catalog_expires = 0


def category_offers(category):
    section, slug = category
    url = API + "/catalog/get-jewels"
    params = {"section": section, "category": slug, "page": 1}
    while True:
        response = get_json("GET", url, params=params, headers=JSON_HEADERS)
        for row in response["results"]:
            if not (code := row.get("vendor_code_alias")) or not row.get("price"):
                continue
            title = " ".join(part for part in (row["title"], row.get("vendor_code")) if part)
            path = f"/{section}/{slug}/jewel/{quote(code, safe='')}"
            yield Offer(title, row["price"], path, row.get("preview_image") or "", code)
        if not response.get("next"):
            break
        params["page"] += 1


def stylegold_offers(base, query):
    global _catalog, _catalog_expires
    with _catalog_lock:
        if monotonic() >= _catalog_expires:
            menu = get_json("GET", API + "/site-structure/get-menu", headers=JSON_HEADERS)
            categories = [
                (section["alias"], category["alias"])
                for section in menu
                if section["alias"] in {"catalog", "catalogsilver", "exclusive"}
                for category in section["categories"]
            ]
            with ThreadPoolExecutor(max_workers=4) as executor:
                groups = executor.map(lambda category: tuple(category_offers(category)), categories)
                _catalog = tuple(offer for group in groups for offer in group)
            _catalog_expires = monotonic() + CATALOG_TTL
        return _catalog


parse_stylegold = partial(parse_offer_feed, "stylegold", BASE, stylegold_offers)
