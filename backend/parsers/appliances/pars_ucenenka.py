from functools import partial

from grouping.conditions import CATALOG_CONDITION

from ..offers import Offer, get_json, parse_offer_feed

CONDITION = CATALOG_CONDITION['ucenenka']


def ucenenka_offers(base, query):
    rows = get_json("GET", base + "/index.php", params={
        "route": "extension/module/d_ajax_search/searchresults",
        "keyword": query,
    })
    for row in rows:
        if row.get("product_id") and row.get("name") and row.get("href"):
            yield Offer(row["name"], row.get("price"), row["href"], row.get("image") or "",
                        row["product_id"], {"condition": CONDITION})


parse_ucenenka = partial(parse_offer_feed, "ucenenka", "https://ucenenka.by", ucenenka_offers)
