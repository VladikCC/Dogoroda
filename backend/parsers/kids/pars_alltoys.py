from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def alltoys_offers(base, query):
    data = get_json("GET", base + "/index.php", params={
        "route": "extension/module/live_search",
        "filter_name": query,
    })
    # No suggestions are encoded as [] instead of {"products": []}.
    if data == []:
        return
    for item in data["products"]:
        title = item["name"].removesuffix("..").strip()
        yield Offer(title, item.get("special") or item.get("price"), item["url"],
                    item.get("image") or "", item.get("product_id"))


parse_alltoys = partial(parse_offer_feed, "alltoys", "https://alltoys.by", alltoys_offers)
