import json

from bs4 import BeautifulSoup, SoupStrainer
import requests

from parsers.core import HEADERS
from parsers.offers import Offer, save_offers


BASE = "https://xistore.by"
JSON_LD = SoupStrainer("script", type="application/ld+json")


def listed_products(content):
    soup = BeautifulSoup(content, "lxml", parse_only=JSON_LD)
    for script in soup.find_all("script", string=True):
        try:
            document = json.loads(script.string)
        except ValueError:
            continue
        if not isinstance(document, dict):
            continue
        for node in document.get("@graph", [document]):
            if node.get("@type") == "ItemList":
                return [entry["item"] for entry in node.get("itemListElement", []) if "item" in entry]
    return None


def json_ld_offers(rows):
    for row in rows:
        offer = row.get("offers") or {}
        if offer.get("priceCurrency") != "BYN" or not row.get("name") or not row.get("url"):
            continue
        yield Offer(row["name"], offer.get("price"), row["url"], row.get("image") or "")


def html_offers(content):
    soup = BeautifulSoup(content, "lxml")
    for card in soup.select(".search__page_item"):
        link = card.select_one("a.search__page_item-name[href]")
        price = card.select_one(".search__page_item-price .price")
        if link is None or price is None:
            continue
        image = card.select_one(".search__page_item-img img")
        src = image.get("data-src") or image.get("src") if image else None
        yield Offer(link.get_text(" ", strip=True), price.get_text("", strip=True),
                    link["href"].split("?")[0], src or "", link.get("data-id_product"))


def parse_xistore(search_name: str, fuzzy_search: bool = True, inaccuracy: int = 10):
    query = search_name.strip()
    if not query:
        raise ValueError("[Xistore] Название товара не может быть пустым")
    response = requests.get(BASE + "/search/", params={"q": query}, headers=HEADERS, timeout=10)
    response.raise_for_status()
    rows = listed_products(response.content)
    offers = html_offers(response.content) if rows is None else json_ld_offers(rows)
    return save_offers("xistore", BASE, query, offers, fuzzy_search, inaccuracy)
