from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def detmir_offers(base, query):
    rows = get_json("GET", "https://api.detmir.by/v2/products/new", params={
        "search": query,
        "searchType": "common",
        "withregion": "BY-MI",
        "platform": "web",
        "limit": 25,
        "exclude": "available",
    })
    for row in rows:
        amount = row.get("price") or {}
        if row.get("isOutOfStock") or amount.get("currency") != "BYN":
            continue
        url = (row.get("link") or {}).get("href")
        image = next(iter(row.get("pictures") or []), {})
        yield Offer(row["title"], amount.get("price"), url or "",
                    image.get("web") or image.get("original") or "", row.get("id"))


parse_detmir = partial(parse_offer_feed, "detmir", "https://detmir.by", detmir_offers)
