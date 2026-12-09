from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

from ..core import HEADERS, normalize_byn_price, shop_url
from ..matching import matches_search
from ..offers import Offer, save_offers

BASE = "https://penbox.by"


def product_offer(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=5)
        response.raise_for_status()
    except requests.RequestException:
        return None

    soup = BeautifulSoup(response.content, "lxml")
    title = soup.select_one("h1")
    if title is None:
        return None
    prices = []
    for price in soup.select(".card .tovar2 strong"):
        amount = normalize_byn_price(price.get_text(" ", strip=True).removeprefix("Цена:").strip())
        if amount is not None:
            prices.append(Decimal(amount))
    if not prices:
        return None
    image = soup.select_one(".card img")
    image_url = shop_url(BASE, image.get("src", "")) if image else None
    return Offer(title.get_text(" ", strip=True), min(prices), url, image_url or "")


def parse_penbox(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[penbox] Название товара не может быть пустым")
    response = requests.get(
        BASE + "/rezultatyi-poiska/", params={"id": 8, "search": query}, headers=HEADERS, timeout=10,
    )
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml")
    urls = {}
    for link in soup.select(".sisea-result h3 a[href]"):
        url = shop_url(BASE, link["href"], product=True)
        if url and urlsplit(url).hostname == "penbox.by" and matches_search(
            query, link.get_text(" ", strip=True), fuzzy_search, inaccuracy,
        ):
            urls[url] = None
    with ThreadPoolExecutor(max_workers=4) as pool:
        offers = [offer for offer in pool.map(product_offer, list(urls)[:10]) if offer]
    return save_offers("penbox", BASE, query, offers, fuzzy_search, inaccuracy)
