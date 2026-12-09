from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


A1_SEARCH_ROUTE = "routes/_public+/catalog/s.$/index"


def decode_a1_data(table, reference=0):
    # React Router stores object keys and values as indices in this table.
    if reference < 0:
        return None
    item = table[reference]
    if isinstance(item, dict):
        return {table[int(key[1:])]: decode_a1_data(table, value) for key, value in item.items()}
    if isinstance(item, list):
        if item and isinstance(item[0], str):
            return None
        return [decode_a1_data(table, value) for value in item]
    return item


def a1_offers(base, query):
    table = get_json("GET", base + "/catalog/s.data", params={"text": query, "_routes": A1_SEARCH_ROUTE})
    data = decode_a1_data(table)[A1_SEARCH_ROUTE]["data"]
    for row in (data.get("productsData") or {}).get("items") or []:
        price = row.get("price") or {}
        price = price.get("forA1") or price.get("promo") or price.get("full") or {}
        title = " ".join(part for part in (row.get("prefix"), row.get("name")) if part)
        slug = row.get("slug")
        if not title or not slug:
            continue
        path = [section["slug"] for section in row.get("path") or []]
        url = "/catalog/p/" + "/".join([*path, slug])
        image = next((attachment["url"] for attachment in row.get("attachments") or []
                      if (attachment.get("mimeType") or "").startswith("image/") and attachment.get("url")), "")
        yield Offer(title, price.get("sum"), url, "https://static.a1.by" + image if image else "", row.get("id"))


parse_a1 = partial(parse_offer_feed, "a1", "https://shop.a1.by", a1_offers)
