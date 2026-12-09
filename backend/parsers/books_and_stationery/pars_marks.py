from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def marks_offers(base, query):
    payload = get_json("GET", base + "/index.php", params={
        "route": "journal3/search",
        "search": query,
    })
    for row in payload.get("response") or []:
        if row.get("href") and row.get("name"):
            yield Offer(row["name"], row.get("special") or row.get("price"), row["href"],
                        row.get("thumb2") or row.get("thumb") or "", row.get("product_id"))


parse_marks = partial(parse_offer_feed, "marks", "https://marks.by", marks_offers)
