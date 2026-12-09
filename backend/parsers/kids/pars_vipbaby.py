from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


BASE = "https://vipbaby.by"


def vipbaby_offers(base, query):
    data = get_json("GET", base + "/api.php", params={"a": "site"})
    for row in data["products"]:
        if row.get("stock") != "in" or not row.get("url"):
            continue
        yield Offer(row["name"], row.get("price"), row["url"], row.get("photo") or "", row["id"])


parse_vipbaby = partial(parse_offer_feed, "vipbaby", BASE, vipbaby_offers)
