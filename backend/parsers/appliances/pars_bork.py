from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def bork_offers(base, query):
    payload = get_json("POST", "https://api.bork.by/search/", json={"q": query})
    for row in payload["response"].get("products") or []:
        price = row.get("price") or {}
        if row.get("canBuy") and "BYN" in price.get("formatted", ""):
            yield Offer(row["name"], price["value"], row["url"], row.get("imageUrl") or "", row["id"])


parse_bork = partial(parse_offer_feed, "bork", "https://www.bork.by", bork_offers)
