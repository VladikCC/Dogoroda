from functools import partial
from bs4 import BeautifulSoup
import requests

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


def cooler_offers(base, _query):
    response = requests.get(base + "/igrovoj_kompjuter.html", headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml")
    for card in soup.select("#computers_block > #komp"):
        link = card.select_one("h2 a[href]")
        details = card.find_next_sibling(class_="sko-orders_block")
        if link is None or details is None:
            continue
        lines = [span.get_text(" ", strip=True) for span in details.find_all("span", recursive=False)]
        if any(line.endswith("Нет") for line in lines):
            continue
        price = next((line.removeprefix("Цена - ") for line in lines if line.startswith("Цена - ")), "")
        image = card.select_one(".komp_left img")
        yield Offer(link.get_text(" ", strip=True), price, link["href"], image.get("src", "") if image else "")


parse_cooler = partial(parse_offer_feed, "cooler", "https://cooler.by", cooler_offers)
