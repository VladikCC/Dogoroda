from functools import partial

from ..offers import Offer, cms_search, parse_offer_feed


def belm_offers(base, query):
    settings = {"extension": {"item_type": "product", "sectionId": ""}}
    for row in cms_search(base, query, settings):
        price = (row.get("calculatePrice") or {}).get("calculatedPriceFormat")
        if (row.get("currency") or {}).get("name") != "BYN":
            continue
        image = row.get("image") or {}
        mini = (image.get("resizes") or {}).get("mini")
        src = mini or (image.get("data") or {}).get("url") or ""
        yield Offer(row["ProductLang"]["name"], price, row["product"]["url"], src)


parse_belm = partial(parse_offer_feed, "belm", "https://belm.by", belm_offers)
