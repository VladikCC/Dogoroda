from functools import partial

from bs4 import BeautifulSoup, SoupStrainer
import requests

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


def diamedicamed_offers(base, query):
    response = requests.get(base + "/search", params={"q": query}, headers=HEADERS, timeout=10)
    response.raise_for_status()
    cards = SoupStrainer("div", class_="slick-product-container")
    for card in BeautifulSoup(response.content, "lxml", parse_only=cards).select(".slick-product-container"):
        link = card.select_one(".product-name a[href]")
        price = card.select_one(".product-price")
        if link is None or price is None:
            continue
        image = card.select_one("img")
        yield Offer(link.get_text(" ", strip=True), price.get_text(" ", strip=True),
                    link["href"], (image.get("srcset") or "") if image else "")


parse_diamedicamed = partial(parse_offer_feed, "diamedicamed", "https://diamedicamed.by", diamedicamed_offers)
