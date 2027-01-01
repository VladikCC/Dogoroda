from decimal import Decimal
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

from ..core import HEADERS, normalize_byn_price, price_facts, shop_url
from ..matching import matches_search
from ..offers import Offer, PartialOffers, load_details, save_offers

BASE = "https://penbox.by"


def product_offer(url):
    response = requests.get(url, headers=HEADERS, timeout=5)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "lxml")
    title = soup.select_one("h1")
    if title is None:
        return None
    prices = []
    for price in soup.select(".card .tovar2 strong"):
        raw = price.get_text(" ", strip=True).removeprefix("Цена:").strip()
        amount = normalize_byn_price(raw)
        if amount is not None:
            prices.append((Decimal(amount), price_facts(raw)))
    if not prices:
        return None
    image = soup.select_one(".card img")
    image_url = shop_url(BASE, image.get("src", "")) if image else None
    amount, facts = min(prices, key=lambda row: row[0])
    if len(prices) > 1:
        facts["price_kind"] = "from"
    return Offer(title.get_text(" ", strip=True), amount, url, image_url or "", facts=facts or None)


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
    offers = load_details(urls, product_offer, limit=10)
    saved = save_offers("penbox", BASE, query, offers, fuzzy_search, inaccuracy)
    return PartialOffers(saved) if getattr(offers, "incomplete", False) else saved
