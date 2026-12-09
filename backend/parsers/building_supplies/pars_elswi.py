from functools import partial

import requests

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


API = "https://api.elswi.by"


def elswi_offers(base, query):
    response = requests.get(API + "/api/products", params={
        "name": query,
        "published": "true",
        "isAvaliable": "true",
        "properties[]": ("cId", "name", "slug", "resource"),
        "properties[values][]": "priceWithVat",
    }, headers={**HEADERS, "Accept": "application/json"}, timeout=10)
    response.raise_for_status()
    for row in response.json():
        price = next(iter(row.get("values") or []), {}).get("priceWithVat")
        image = next((resource["src"] for resource in row.get("resource", [])
                      if resource.get("type") == "image" and resource.get("src")), "")
        yield Offer(row["name"], price, row.get("slug") or "",
                    API + image if image else "", row.get("cId"))


parse_elswi = partial(parse_offer_feed, "elswi", "https://elswi.by", elswi_offers)
