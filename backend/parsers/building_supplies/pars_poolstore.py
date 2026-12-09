from concurrent.futures import ThreadPoolExecutor
import json
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup, SoupStrainer

from ..core import HEADERS, shop_url
from ..matching import matches_search
from ..offers import Offer, save_offers

BASE = "https://pool-store.by"


def product_offer(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=5)
        response.raise_for_status()
    except requests.RequestException:
        return None

    scripts = SoupStrainer("script", type="application/ld+json")
    soup = BeautifulSoup(response.content, "lxml", parse_only=scripts)
    for script in soup.find_all("script"):
        try:
            row = json.loads(script.string or "", strict=False)
        except ValueError:
            continue
        if not isinstance(row, dict) or row.get("@type") != "Product":
            continue
        price = row.get("offers") or {}
        if price.get("priceCurrency") == "BYN":
            return Offer(row.get("name"), price.get("price"), price.get("url") or url, row.get("image") or "")
    return None


def parse_poolstore(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[poolstore] Название товара не может быть пустым")
    response = requests.get(BASE + "/rezultatyi-poiska/", params={"query": query}, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml", parse_only=SoupStrainer("a", class_="search-link"))
    urls = {}
    for link in soup.find_all("a", href=True):
        url = shop_url(BASE, link["href"], product=True)
        if url and urlsplit(url).hostname == "pool-store.by" and matches_search(
            query, link.get_text(" ", strip=True), fuzzy_search, inaccuracy,
        ):
            urls[url] = None
    with ThreadPoolExecutor(max_workers=4) as pool:
        offers = [offer for offer in pool.map(product_offer, list(urls)[:10]) if offer]
    return save_offers("poolstore", BASE, query, offers, fuzzy_search, inaccuracy)
