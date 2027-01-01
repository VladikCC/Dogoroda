import json
from functools import partial
from urllib.parse import parse_qs, urlsplit

import requests

from ..core import HEADERS
from ..offers import Offer, get_json, parse_offer_feed


A1_SEARCH_ROUTE = "routes/_public+/catalog/s.$/index"
A1_PRODUCT_ROUTE = "routes/_public+/catalog/p.$/index"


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


def search_items(base, query):
    params = {"text": query, "_routes": A1_SEARCH_ROUTE}
    table = get_json("GET", base + "/catalog/s.data", params=params)
    # A1 selects a category via a React Router redirect, not an HTTP redirect.
    if table and isinstance(table[0], list) and table[0][:1] == ["SingleFetchRedirect"]:
        target = urlsplit(decode_a1_data(table, table[0][1])["redirect"])
        if target.path.startswith('/catalog/p/'):
            # Product responses include deferred data on subsequent lines.
            response = requests.get(base + target.path + '.data', headers=HEADERS,
                                    params={'_routes': A1_PRODUCT_ROUTE}, timeout=10)
            response.raise_for_status()
            product = json.loads(response.content.splitlines()[0])
            data = decode_a1_data(product)[A1_PRODUCT_ROUTE]['data']
            return [data['productOffer']] if data.get('available') else []
        category = parse_qs(target.query).get("category")
        if target.path != "/catalog/s" or not category:
            raise ValueError("Unsupported A1 search redirect")
        table = get_json("GET", base + "/catalog/s.data", params={**params, "category": category[0]})
        if table and isinstance(table[0], list):
            raise ValueError("Repeated A1 search redirect")
    data = decode_a1_data(table)[A1_SEARCH_ROUTE]["data"]
    return (data.get("productsData") or {}).get("items") or []


def a1_offers(base, query):
    for row in search_items(base, query):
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
