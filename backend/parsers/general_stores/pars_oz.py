from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def oz_offers(base, query):
    payload = get_json("GET", base + "/search/suggest", params={"term": query})
    for row in payload.get("products") or []:
        if row.get("name") and row.get("url"):
            yield Offer(row["name"], row.get("price"), row["url"], row.get("image") or "", row.get("id"))


parse_oz = partial(parse_offer_feed, "oz", "https://oz.by", oz_offers)
