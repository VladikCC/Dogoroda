from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def askona_offers(base, query):
    data = get_json("GET", "https://sort.diginetica.net/search", params={
        "apiKey": "9O86RSD344",
        "st": query,
        "strategy": "advanced_xname",
        "fullData": "true",
        "size": 20,
    })
    for item in data["products"]:
        if item.get("available") and item.get("link_url"):
            yield Offer(item["name"], item.get("price"), item["link_url"],
                        item.get("image_url") or "", item.get("id"))


parse_askona = partial(parse_offer_feed, "askona", "https://askona.by", askona_offers)
