from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def muzforte_offers(base, query):
    rows = get_json("GET", base + "/muzfortehome-block-searchline/", params={
        "sldo": "ajaxSearchItems",
        "_block_id": "617201606",
        "term": query,
    })
    for row in rows:
        if row.get("type") == "product" and row.get("currency_code") == "BYN":
            yield Offer(
                row.get("value"), row.get("price_amount"), row.get("url"),
                row.get("image") or "", row.get("product_id"),
            )


parse_muzforte = partial(parse_offer_feed, "muzforte", "https://muzforte.by", muzforte_offers)
