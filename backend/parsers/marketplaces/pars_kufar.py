"""Kufar listing API and gallery format from github.com/Svveare/parser-kufar (kufar_fetch.py)."""
from decimal import Decimal

import requests

from grouping.search import requests_accessory, terms

from ..facts import product_facts
from ..offers import Offer, PartialOffers, get_json, save_offers

BASE = "https://www.kufar.by"
SEARCH = "https://api.kufar.by/search-api/v2/search/rendered-paginated"
CONDITIONS = {"2": "new", "1": "used"}
# Listing and seller metadata must not become product identity fields.
IGNORE = {
    "condition", "category", "region", "area", "address", "coordinates", "metro",
    "remuneration_type", "regular_price", "possible_exchange", "shop_guarantee",
    "users_synonyms", "b2c_availability", "installment_pro", "content_video",
    "trademark", "auction",
}
ATTRIBUTES = {
    "phablet_phones_memory": "storage", "phablet_phones_ram": "ram",
    "phablet_tablets_memory": "storage", "phablet_tablets_ram": "ram",
    "computer_equipment_laptops_ram": "ram", "computers_laptop_hdd_volume": "storage",
}


def label(param):
    value = param.get("vl")
    if isinstance(value, list):
        return ", ".join(sorted(str(part) for part in value if part))
    return str(value or "").strip()


def listing_offer(ad, condition):
    ad_id = str(ad.get("ad_id") or "")
    cents = str(ad.get("price_byn") or "")
    if (ad.get("type") != "sell" or str(ad.get("remuneration_type")) != "1"
            or not ad_id.isdecimal() or not cents.isdecimal() or not int(cents)):
        return None

    params = {p["p"]: p for p in ad.get("ad_parameters") or [] if p.get("p")}
    if str(params.get("condition", {}).get("v")) != condition:
        return None

    attributes = {}
    brand = None
    for key, param in params.items():
        if key in IGNORE or key.startswith(("delivery_", "safedeal_", "multiregion_")):
            continue
        value = label(param)
        if not value or value == "-":
            continue
        if key == "brand" or key.endswith("_brand"):
            brand = value
        else:
            # Keep full catalogue model labels distinct from numeric model tokens in titles.
            field = "color" if key.endswith("_color") else ATTRIBUTES.get(key, key)
            attributes[field] = value

    category = label(params.get("category", {}))
    facts = product_facts(brand=brand, categories=[category] if category else None,
                          attributes=attributes, condition=CONDITIONS[condition])
    path = next((img["path"] for img in ad.get("images") or [] if img.get("path")), "")
    image = "https://rms.kufar.by/v1/gallery/" + path.lstrip("/") if path else ""
    return Offer(ad.get("subject"), Decimal(cents).scaleb(-2), f"/item/{ad_id}", image, ad_id, facts)


def unrelated_category(query, facts):
    # Some accessory listings use only the compatible device name as their title.
    category = facts.get("category", "")
    if requests_accessory(query.casefold()):
        return False
    words = set(terms(query))
    if words & {"iphone", "смартфон", "телефон", "ноутбук", "наушники", "планшет"}:
        if category in {"Аксессуары для телефонов", "Комплектующие для телефонов",
                        "Периферия и аксессуары", "Комплектующие"}:
            return True
    if words == {"велосипед"}:
        subtype = facts.get("attributes", {}).get("bicycles_type")
        return category in {"Аксессуары", "Запчасти"} or subtype in {
            "Велоэкипировка", "Велозапчасти", "Велоаксессуары",
        }
    if words == {"диван"}:
        return category in {"Текстиль и ковры", "Мебельная фурнитура и составляющие"}
    return False


def parse_kufar(search_name, fuzzy_search=True, inaccuracy=10, *, include_used=False):
    query = search_name.strip()
    if not query:
        raise ValueError("[Kufar] Название товара не может быть пустым")

    # Separate pages keep used ads from displacing new offers when the filter is enabled.
    offers = []
    failed = False
    for condition in (CONDITIONS if include_used else ("2",)):
        try:
            data = get_json("GET", SEARCH, headers={"Referer": BASE + "/", "Origin": BASE},
                            params={"lang": "ru", "query": query, "size": 100, "cnd": condition})
            if not isinstance(data, dict) or not isinstance(data.get("ads"), list):
                raise ValueError("Invalid Kufar listing")
        except (requests.RequestException, ValueError):
            if not include_used or failed:
                raise
            failed = True
            continue
        for ad in data["ads"]:
            if isinstance(ad, dict) and (offer := listing_offer(ad, condition)):
                if not unrelated_category(query, offer.facts):
                    offers.append(offer)

    saved = save_offers("kufar", BASE, query, offers, fuzzy_search, inaccuracy)
    return PartialOffers(saved) if failed else saved
