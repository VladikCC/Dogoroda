from functools import partial

from bs4 import BeautifulSoup, SoupStrainer
import requests

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


def ami_offers(base, query):
    response = requests.get(base + "/catalog/", params={"q": query}, headers=HEADERS, timeout=10)
    response.raise_for_status()
    cards = SoupStrainer("a", class_="catalog-item")
    for card in BeautifulSoup(response.content, "lxml", parse_only=cards).select("a[href]"):
        title = card.select_one(".catalog-item__name")
        price = card.select_one('[class^="price-bottom-"]')
        if title is None or price is None:
            continue
        amount = price.get_text(" ", strip=True).removesuffix("*").strip()
        image = card.select_one("img")
        yield Offer(title.get_text(" ", strip=True), amount, card["href"],
                    (image.get("src") or "") if image else "")


parse_ami = partial(parse_offer_feed, "ami", "https://amihome.by", ami_offers)
