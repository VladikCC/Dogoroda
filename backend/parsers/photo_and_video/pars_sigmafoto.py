from functools import partial

import requests
from bs4 import BeautifulSoup

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


def sigmafoto_offers(base, query):
    response = requests.get(base + "/search/", params={"filter_name": query}, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml")
    for card in soup.select(".product-grid > div"):
        title = card.select_one(".name a")
        price = card.select_one(".price-new") or card.select_one(".price")
        if title is None or price is None:
            continue
        amount = price.get_text(" ", strip=True).removesuffix("б/руб.").strip()
        image = card.select_one(".image img")
        yield Offer(title.get_text(" ", strip=True), amount, title.get("href"), image.get("src", "") if image else "")


parse_sigmafoto = partial(parse_offer_feed, "sigmafoto", "https://sigma-foto.by", sigmafoto_offers)
