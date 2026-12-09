from functools import partial
import json
import re

import requests

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


TECHNOBAR_TRANSLITERATION = str.maketrans(dict(zip(
    "абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
    ("a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l", "m", "n",
     "o", "p", "r", "s", "t", "u", "f", "h", "ts", "ch", "sh", "sch", "", "y", "",
     "e", "yu", "ya"),
)))


TECHNOBAR_PRODUCT = re.compile(r'"product"\s*:\s*(?=\{)')


def technobar_offers(base, query):
    response = requests.get(
        base + "/search", params={"q": query},
        headers={**HEADERS, "Accept": "text/x-component", "RSC": "1"}, timeout=10,
    )
    response.raise_for_status()
    # The React Server Components stream carries the catalog card props as JSON.
    data = response.content.decode("utf-8")
    decoder = json.JSONDecoder()
    for match in TECHNOBAR_PRODUCT.finditer(data):
        row, _ = decoder.raw_decode(data, match.end())
        product_id = row.get("id")
        name = row.get("name")
        if product_id is None or not name or row.get("totalPrice") is None:
            continue
        ascii_name = name.lower().translate(TECHNOBAR_TRANSLITERATION)
        slug = re.sub(r"[^a-z0-9]+", "-", ascii_name).strip("-")[:80].rstrip("-") or "tovar"
        url = f"/products/{product_id}-{slug}"
        yield Offer(name, row["totalPrice"], url, row.get("image") or "", product_id)


parse_technobar = partial(parse_offer_feed, "technobar", "https://technobar.by", technobar_offers)
