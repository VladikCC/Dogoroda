from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def ichiba_offers(base, query):
    data = get_json("GET", base + "/api/search", params={"q": query, "offset": 0, "limit": 24})
    for row in data.get("items") or []:
        if row.get("status") != "PUBLISHED" or row.get("saleType") != "FIXED" or row.get("priceNegotiable"):
            continue
        if not row.get("title") or not row.get("id"):
            continue
        slug = row["id"] + ("-" + row["slug"] if row.get("slug") else "")
        images = (row.get("cover") or {}).get("urls") or {}
        yield Offer(row["title"], row.get("price"), "/item/" + slug,
                    images.get("m") or images.get("s") or "", row["id"])


parse_ichiba = partial(parse_offer_feed, "ichiba", "https://ichiba.by", ichiba_offers)
