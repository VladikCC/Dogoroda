from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def bildshop_offers(base, query):
    data = get_json("GET", base + "/api/search", params={"text": query, "quick_search": "true"})
    for row in data["products"]:
        if not row.get("stock"):
            continue
        image = next(iter(row.get("images") or []), {})
        formats = image.get("webp") or image.get("jpeg") or {}
        yield Offer(row["displayName"], row.get("currentPrice"), row.get("url") or "",
                    formats.get("normal") or "", row.get("id"))


parse_bildshop = partial(parse_offer_feed, "bildshop", "https://bild-shop.by", bildshop_offers)
