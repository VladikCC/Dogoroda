from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def pinskdrev_offers(base, query):
    data = get_json("GET", "https://sort.diginetica.net/search", params={
        "apiKey": "J753IAOZB5",
        "st": query,
        "strategy": "advanced_xname",
        "size": 24,
        "fullData": "true",
    })
    for row in data.get("products") or []:
        if row.get("available"):
            yield Offer(
                row.get("name"), row.get("price"), row.get("link_url"),
                row.get("image_url") or "", row.get("id"),
            )


parse_pinskdrev = partial(parse_offer_feed, "pinskdrev", "https://pinskdrev.by", pinskdrev_offers)
