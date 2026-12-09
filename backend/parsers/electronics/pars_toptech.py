from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def toptech_offers(base, query):
    payload = get_json("GET", base + "/api/strapi/search", params={
        "s": query, "offset": 0, "limit": 24, "sort": "relevance",
    })
    for row in payload["products"]:
        image = row.get("image") or {}
        filename = image.get("hash", "") + image.get("ext", "")
        image_path = "/img/product/294/auto/" + filename if filename else ""
        yield Offer(row["title"], row.get("newprice") or row["price"], "/product/" + row["slug"], image_path, row["id"])


parse_toptech = partial(parse_offer_feed, "toptech", "https://toptech.by", toptech_offers)
