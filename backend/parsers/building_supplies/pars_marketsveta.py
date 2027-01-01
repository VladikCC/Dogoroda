from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def marketsveta_offers(base, query):
    data = get_json("GET", base + "/api/search/preview", params={"q": query})
    for row in (data.get("data") or {}).get("products") or []:
        if row.get("slug"):
            image = row.get("mainImage") or ""
            # The storefront serves these files under /cdn/products/.
            image = image.replace("https://cdn.market-sveta.com/products/products/", "/cdn/products/", 1)
            yield Offer(
                row.get("name"), row.get("price"), f"/product/{row['slug']}/",
                image, row.get("id"),
            )


parse_marketsveta = partial(
    parse_offer_feed, "marketsveta", "https://www.marketsveta.by", marketsveta_offers,
)
