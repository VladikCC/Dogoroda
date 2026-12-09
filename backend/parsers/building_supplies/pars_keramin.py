from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def keramin_offers(base, query):
    data = get_json("GET", "https://sort.diginetica.net/search", params={
        "apiKey": "C2K736ST5N",
        "st": query,
        "size": 20,
        "fullData": "true",
        "strategy": "advanced_xname",
        "showUnavailable": "false",
    })
    for row in data.get("products") or []:
        if row.get("name") and row.get("link_url"):
            yield Offer(row["name"], row.get("price"), row["link_url"],
                        row.get("image_url") or "", row.get("id"))


parse_keramin = partial(parse_offer_feed, "keramin", "https://keramin.by", keramin_offers)
