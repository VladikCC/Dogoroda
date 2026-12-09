from functools import partial
import json

from bs4 import BeautifulSoup
import requests

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


def luch_offers(base, query):
    response = requests.get(base + "/search/", params={"q": query}, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml")
    for card in soup.select(".catalog-list .grid > .item[data-ga4-product]"):
        link = card.select_one("a.block__link[href]")
        if link is None:
            continue
        try:
            data = json.loads(card["data-ga4-product"])
        except json.JSONDecodeError:
            continue
        item = data.get("item") or {}
        if data.get("currency") != "BYN" or not item.get("item_name"):
            continue
        image = link.select_one("img[src]")
        yield Offer(item["item_name"], item.get("price"), link["href"],
                    image["src"] if image else "", item.get("item_id"))


parse_luch = partial(parse_offer_feed, "luch", "https://luch.by", luch_offers)
