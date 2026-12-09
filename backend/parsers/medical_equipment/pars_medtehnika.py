from concurrent.futures import ThreadPoolExecutor
import json

from bs4 import BeautifulSoup, SoupStrainer
import requests

from ..core import HEADERS, shop_url
from ..matching import matches_search
from ..offers import Offer, save_offers


BASE = "https://medtehnika.by"


def product_offer(url):
    try:
        response = requests.get(url, headers=HEADERS, timeout=(3, 5))
        response.raise_for_status()
    except requests.RequestException:
        return None

    scripts = SoupStrainer("script", type="application/ld+json")
    for script in BeautifulSoup(response.content, "lxml", parse_only=scripts).find_all("script"):
        try:
            item = json.loads(script.string or "")
        except json.JSONDecodeError:
            continue
        if isinstance(item, dict) and item.get("@type") == "Product":
            sale = item.get("offers") or {}
            if sale.get("priceCurrency") == "BYN" and item.get("name"):
                return Offer(item["name"], sale.get("price"), url, item.get("image") or "")
    return None


def parse_medtehnika(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[medtehnika] Название товара не может быть пустым")
    response = requests.get(BASE + "/rezultat-poiska.html", params={"search": query},
                            headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml")
    urls = dict.fromkeys(
        shop_url(BASE, link["href"], product=True)
        for link in soup.select('.s-article h3 > a[href^="katalog/"][href$=".html"]')
        if matches_search(query, link.get_text(" ", strip=True), fuzzy_search, inaccuracy)
    )
    if not urls:
        return []
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(product_offer, list(urls)[:6]))
    return save_offers("medtehnika", BASE, query, filter(None, results), fuzzy_search, inaccuracy)
