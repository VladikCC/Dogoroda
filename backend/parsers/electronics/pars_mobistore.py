from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def mobistore_offers(base, query):
    payload = get_json("GET", base + "/ajax/search_products.php", params={"query": query, "limit": 20})
    for item in (payload.get("suggestions") or {}).get("products") or []:
        row = item["data"]
        # The API's /products/ URL redirects to the product's public page.
        url = "/" + row["url"].removeprefix("/products/").lstrip("/")
        yield Offer(row["name"], row.get("min_price"), url, row.get("image") or "",
                    facts={"price_kind": "from"})


parse_mobistore = partial(parse_offer_feed, "mobistore", "https://mobistore.by", mobistore_offers)
