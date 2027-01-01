import json

from bs4 import BeautifulSoup
import requests

from ..core import HEADERS
from ..offers import Offer, PartialOffers, save_offers


def luch_offers(content):
    soup = BeautifulSoup(content, "lxml")
    for card in soup.select(".catalog-list .grid > .item[data-ga4-product]"):
        link = card.select_one("a.block__link[href]")
        if link is None:
            continue
        try:
            data = json.loads(card["data-ga4-product"])
        except json.JSONDecodeError:
            continue
        if not isinstance(data, dict) or not isinstance(data.get('item'), dict):
            continue
        item = data["item"]
        if data.get("currency") != "BYN" or not item.get("item_name"):
            continue
        image = link.select_one("img[src]")
        yield Offer(item["item_name"], item.get("price"), link["href"],
                    image["src"] if image else "", item.get("item_id"))


def parse_luch(search_name, fuzzy_search=True, inaccuracy=10):
    base = "https://luch.by"
    query = search_name.strip()
    if not query:
        raise ValueError("[luch] Название товара не может быть пустым")
    response = requests.get(base + "/search/", params={"q": query}, headers=HEADERS, timeout=10)
    # Luch sometimes fails after rendering valid product cards. Only salvage
    # those cards, and keep the shop in failed_shops to signal partial results.
    if response.status_code != 500:
        response.raise_for_status()
    rows = save_offers("luch", base, query, luch_offers(response.content), fuzzy_search, inaccuracy)
    if response.status_code == 500:
        if not rows:
            response.raise_for_status()
        return PartialOffers(rows)
    return rows
