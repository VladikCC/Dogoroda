from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def newton_offers(base, query):
    url = "https://api.searchbooster.net/api/91f0e803-d85b-4877-a808-fe0b1cf41ba7/search"
    payload = get_json("GET", url, params={"query": query, "limit": 30, "client": "desktop"})
    for row in payload.get("offers") or []:
        if row.get("currency") != "BYN" or not row.get("name") or not row.get("url"):
            continue
        image = next(iter(row.get("pictures") or []), "")
        yield Offer(row["name"], row.get("price"), row["url"], image, row.get("id"))


parse_newton = partial(parse_offer_feed, "newton", "https://newton.by", newton_offers)
