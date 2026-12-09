from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def marketsveta_offers(base, query):
    data = get_json("GET", base + "/api/search/preview", params={"q": query})
    for row in (data.get("data") or {}).get("products") or []:
        if row.get("slug"):
            yield Offer(
                row.get("name"), row.get("price"), f"/product/{row['slug']}/",
                row.get("mainImage") or "", row.get("id"),
            )


parse_marketsveta = partial(
    parse_offer_feed, "marketsveta", "https://www.marketsveta.by", marketsveta_offers,
)
