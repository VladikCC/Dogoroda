from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def gost_offers(base, query):
    data = get_json("GET", base + "/api/products", params={"search": query, "limit": 24})
    for row in data["data"]:
        if row.get("priceCurrency") != "BYN" or not row.get("slug"):
            continue
        image = next(iter(row.get("images") or []), {})
        yield Offer(row["name"], row.get("priceValue"), "/product/" + row["slug"],
                    image.get("url") or "", row["id"])


parse_gost = partial(parse_offer_feed, "gost", "https://gost.by", gost_offers)
