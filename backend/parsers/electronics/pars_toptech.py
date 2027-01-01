import requests

from ..core import normalize_byn_price
from ..offers import Offer, PartialOffers, get_json, save_offers


BASE = "https://toptech.by"


def parse_toptech(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        return []
    offers = {}
    offset = 0
    complete = False
    # Guard against an endpoint that repeats the first page or never stops.
    for _ in range(12):
        try:
            payload = get_json("GET", BASE + "/api/strapi/search", params={
                "s": query, "offset": offset, "limit": 96, "sort": "relevance",
            })
            rows = payload["products"]
            total = int(payload.get("total", offset + len(rows)))
        except (requests.RequestException, ValueError, KeyError, TypeError):
            if not offers:
                raise
            break
        before = len(offers)
        for row in rows:
            image = row.get("image") or {}
            filename = image.get("hash", "") + image.get("ext", "")
            image_path = "/img/product/294/auto/" + filename if filename else ""
            price = normalize_byn_price(str(row.get("newprice"))) or row.get("price")
            offers.setdefault(row["id"], Offer(row["title"], price, "/product/" + row["slug"],
                                               image_path, row["id"]))
        offset += len(rows)
        if offset >= total:
            complete = len(offers) >= total
            break
        if before == len(offers):
            break
    saved = save_offers("toptech", BASE, query, offers.values(), fuzzy_search, inaccuracy)
    return saved if complete else PartialOffers(saved)
