from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def insales_offers(base, query):
    rows = get_json("GET", base + "/search.json", params={"page_size": 20, "lang": "ru", "q": query})
    for row in rows:
        if row.get("available") and row.get("title") and row.get("url"):
            image = row.get("first_image") or {}
            yield Offer(row["title"], row.get("price_min"), row["url"], image.get("thumb_url") or "", row.get("id"),
                        {"price_kind": "from"} if row.get("price_max") != row.get("price_min") else None)


parse_svetilnik = partial(parse_offer_feed, "svetilnik", "https://svetilnik.by", insales_offers)
