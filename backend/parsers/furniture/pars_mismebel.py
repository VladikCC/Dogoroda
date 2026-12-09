from functools import partial

from bs4 import BeautifulSoup

from ..offers import Offer, get_json, parse_offer_feed


def mismebel_offers(base, query):
    data = get_json("GET", base + "/wp-admin/admin-ajax.php", params={
        "action": "mismebel_search",
        "search": query,
    })
    for row in data.get("data") or []:
        if row.get("type") != "product" or not row.get("price"):
            continue
        price = BeautifulSoup(row["price"], "lxml")
        current_amount = price.select_one("ins .amount, .amount:not(del .amount)")
        if current_amount:
            yield Offer(
                row.get("title"), current_amount.get_text(" ", strip=True),
                row.get("url"), row.get("image") or "", row.get("id"),
            )


parse_mismebel = partial(parse_offer_feed, "mismebel", "https://mismebel.by", mismebel_offers)
