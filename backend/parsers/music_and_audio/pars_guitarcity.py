from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def guitarcity_offers(base, query):
    data = get_json("GET", base + "/index.php", params={
        "route": "product/product/autocomplete",
        "filter_name": query,
    })
    for row in data:
        if row.get("href") and row.get("name"):
            yield Offer(row["name"], row.get("special") or row.get("price"), row["href"],
                        row.get("image") or "", row.get("product_id"))


parse_guitarcity = partial(parse_offer_feed, "guitarcity", "https://guitarcity.by", guitarcity_offers)
