from decimal import Decimal
from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def fotosale_offers(base, query):
    rows = get_json("GET", base + "/wp-json/wc/store/products", params={
        "search": query,
        "per_page": 24,
        "_fields": "id,name,permalink,prices,images",
    })
    for row in rows:
        prices = row["prices"]
        amount = prices.get("price")
        # This store uses the legacy BYR code for the same amounts it displays in BYN.
        if prices.get("currency_code") not in {"BYR", "BYN"} or not str(amount).isdigit():
            continue
        price = Decimal(amount).scaleb(-prices["currency_minor_unit"])
        image = next(iter(row.get("images") or []), {})
        yield Offer(row["name"], price, row["permalink"], image.get("src") or "", row["id"])


parse_fotosale = partial(parse_offer_feed, "fotosale", "https://fotosale.by", fotosale_offers)
