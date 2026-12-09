from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


def santime_offers(base, query):
    data = get_json("GET", base + "/api/catalog/products", params={
        "name": query,
        "page": 0,
        "size": 24,
    })
    for row in data.get("content") or []:
        slug = row.get("variantSlug")
        if not slug:
            continue
        image = next(iter(row.get("images") or []), {})
        thumbnails = (image.get("srcset") or "").split()
        yield Offer(
            row.get("name"), row.get("price"), f"/product/{slug}",
            thumbnails[0] if thumbnails else "", row.get("variantId"),
        )


parse_santime = partial(parse_offer_feed, "santime", "https://santime.by", santime_offers)
