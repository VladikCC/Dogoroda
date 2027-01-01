from decimal import Decimal
from functools import partial
from threading import Lock
from time import monotonic

from ..facts import product_facts
from ..offers import Offer, get_json, parse_offer_feed


BASE = "https://vsedivany.by"
CATALOG_TTL = 60
_catalog_lock = Lock()
_catalog = ()
_catalog_expires = 0


def load_catalog(base):
    global _catalog, _catalog_expires
    with _catalog_lock:
        if monotonic() >= _catalog_expires:
            rows = get_json("GET", base + "/data/products-lite.json")
            offers = []
            for row in rows:
                prices = [
                    (Decimal(str(variant["price"])), variant)
                    for variant in row["modifications"]
                    if variant.get("price") and variant["price"] > 0
                ]
                if not prices:
                    continue
                price, variant = min(prices, key=lambda offer: offer[0])
                image = next(iter(variant.get("images") or []), "")
                # The sofa section also lists armrests and individual modules.
                category = (row.get("category") or {}).get("name")
                sofa = row.get("sofaType") and category == "Диваны"
                fabric = variant.get("fabricName")
                multiple = len(prices) > 1 or fabric == "Ткань на выбор"
                facts = product_facts(
                    brand=(row.get("brand") or {}).get("name"),
                    categories=["Диван"] if sofa else None,
                    attributes={"configuration": row.get("sofaType"), "mechanism": row.get("mechanism"),
                                "material": fabric, "color": variant.get("colorName"),
                                **(row.get("dimensions") or {})},
                    variant_scope="multiple" if multiple else None,
                    price_kind="from" if len(prices) > 1 or variant.get("priceFrom") is not False
                    else "on_order" if variant.get("inStock") is False else None,
                )
                offers.append(Offer(row["name"], price, row["path"], image, row["id"], facts))
            _catalog = tuple(offers)
            _catalog_expires = monotonic() + CATALOG_TTL
        return _catalog


def vsedivany_offers(base, query):
    return load_catalog(base)


parse_vsedivany = partial(parse_offer_feed, "vsedivany", BASE, vsedivany_offers)
