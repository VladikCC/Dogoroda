from decimal import Decimal
from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def profdoors_offers(base, query):
    rows = get_json("GET", base + "/", params={
        "rest_route": "/wc/store/products",
        "search": query,
        "per_page": 24,
        "_fields": "id,name,permalink,prices.price,prices.currency_minor_unit,prices.currency_code,images",
    })
    for row in rows:
        prices = row["prices"]
        amount = prices.get("price")
        if prices.get("currency_code") != "BYN" or not str(amount).isdigit():
            continue
        price = Decimal(amount).scaleb(-prices["currency_minor_unit"])
        image = next(iter(row.get("images") or []), {})
        yield Offer(row["name"], price, row["permalink"], image.get("thumbnail") or "", row["id"])


parse_profdoors = partial(parse_offer_feed, "profdoors", "https://profdoors.by", profdoors_offers)
