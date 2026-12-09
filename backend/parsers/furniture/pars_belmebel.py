from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def belmebel_offers(base, query):
    data = get_json("GET", base + "/api/search/products", params={"query": query})
    for item in data["data"]:
        alias = item.get("urlAlias")
        if not alias:
            continue
        title = " ".join(part for part in (item.get("name"), item.get("subtitle")) if part)
        image = item.get("image") or {}
        yield Offer(title, item.get("discountPrice") or item.get("price"),
                    f"/products/{alias}", image.get("url") or "", item.get("id"))


parse_belmebel = partial(parse_offer_feed, "belmebel", "https://belmebel.by", belmebel_offers)
