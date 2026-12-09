from decimal import Decimal
from functools import partial
import json

from ..offers import Offer, get_json, parse_offer_feed


def artshop_offers(base, query):
    data = get_json("GET", "https://store.tildaapi.biz/api/getproductslist/", params={
        "storepartuid": "420683236901",
        "recid": "434875951",
        "size": 20,
        "filters[query]": query,
    })
    for row in data["products"]:
        amount = row.get("price")
        if not amount:
            continue
        image = next(iter(json.loads(row.get("gallery") or "[]")), {})
        url = row.get("url") or ""
        if url.startswith("http://artshop.by/"):
            url = "https://" + url.removeprefix("http://")
        yield Offer(row["title"], format(Decimal(amount).quantize(Decimal("0.01")), "f"),
                    url, image.get("img") or "", row.get("uid"))


parse_artshop = partial(parse_offer_feed, "artshop", "https://artshop.by", artshop_offers)
