from functools import partial

import requests

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


def septaria_offers(base, query):
    response = requests.get(base + "/api/proxy/products", params={
        "title": query,
        "page": 0,
        "size": 24,
    }, headers={
        **HEADERS,
        "X-Currency": "BYN",
        "X-Requested-With": "XMLHttpRequest",
    }, timeout=10)
    response.raise_for_status()
    for row in response.json().get("content") or []:
        product_id = row.get("id")
        if not product_id or row.get("currency") != "BYN" or row.get("isAdvertisement"):
            continue
        yield Offer(
            row.get("title"), row.get("currentPrice"), f"/card/{product_id}",
            row.get("imageUrl") or "", product_id,
        )


parse_septaria = partial(parse_offer_feed, "septaria", "https://septaria.by", septaria_offers)
