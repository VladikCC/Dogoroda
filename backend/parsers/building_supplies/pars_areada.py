from functools import partial
import re

from bs4 import BeautifulSoup
import requests

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


UNITS = {"шт": "шт", "карта": "карта", "м2": "м²", "м²": "м²", "секцию": "секция"}


def areada_offers(base, query):
    response = requests.get(base + "/rezultaty-poiska.html", params={
        "do": "oneword",
        "search": query,
    }, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml")
    for card in soup.select(".figure-grid"):
        link = card.select_one(".zag2 a[href]")
        price_element = card.select_one(".price span")
        if link is None or price_element is None:
            continue
        # The price is per piece or sheet, and is omitted entirely for some cards.
        raw = price_element.get_text(" ", strip=True)
        price = raw.removeprefix("Цена:").strip()
        facts = None
        if unit := re.search(r"\s*/\s*(?:за\s+)?(шт|карта|м2|м²|секцию)\.?$", price, re.I):
            facts = {"sell_unit": UNITS[unit[1].lower()]}
            price = price[:unit.start()].strip()
        image = card.select_one(".image img")
        yield Offer(link.get_text(" ", strip=True), price, link["href"],
                    (image.get("data-src") or image.get("src") or "") if image else "", facts=facts)


parse_areada = partial(parse_offer_feed, "areada", "https://areada.by", areada_offers)
