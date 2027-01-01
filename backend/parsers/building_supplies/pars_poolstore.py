import json
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup, SoupStrainer

from grouping.search import terms

from ..core import HEADERS, listing_status, normalize_byn_price, shop_url
from ..matching import matches_search
from ..offers import Offer, PartialOffers, load_details, save_offers

BASE = "https://pool-store.by"


FILTER_TYPES = {"песочный", "картриджный", "диатомовый"}


def filter_type(soup):
    for row in soup.select("table.additional-attributes tr"):
        cells = row.find_all(["th", "td"])
        if len(cells) == 2 and cells[0].get_text(strip=True).rstrip(":").casefold() == "тип фильтра":
            value = cells[1].get_text(strip=True).casefold()
            if value in FILTER_TYPES:
                return value
    return None


def product_offer(url):
    response = requests.get(url, headers=HEADERS, timeout=5)
    response.raise_for_status()

    soup = BeautifulSoup(response.content, "lxml", from_encoding="utf-8")
    label = soup.select_one(".product-info .available")
    status = listing_status(label) if label else ""
    if status == "unavailable":
        return None
    if label and "уточн" in label.get_text(" ", strip=True).casefold():
        status = "check_stock"
    cost = soup.select_one(".product-info .product-fl-b__price .msoptionsprice-cost")
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            row = json.loads(script.string or "", strict=False)
        except ValueError:
            continue
        if not isinstance(row, dict) or row.get("@type") != "Product":
            continue
        price = row.get("offers") or {}
        if not isinstance(price, dict) or price.get("priceCurrency") != "BYN":
            continue
        stock = str(price.get("availability", "")).rstrip("/").split("/")[-1]
        if stock in {"OutOfStock", "SoldOut", "Discontinued"}:
            return None
        if stock in {"PreOrder", "BackOrder", "PreSale"} and not status:
            status = "on_order"
        if not status and stock != "InStock" and not (label and "в наличии" in label.get_text().casefold()):
            status = "check_stock"
        if cost and normalize_byn_price(cost.get_text()) != normalize_byn_price(str(price.get("price"))):
            status = "check_stock"
        title = row.get("name") or ""
        words = set(terms(title))
        if "фильтр" in words and not words & FILTER_TYPES:
            subtype = filter_type(soup)
            if subtype:
                title += " — " + subtype
        return Offer(title, price.get("price"), price.get("url") or url, row.get("image") or "",
                     facts={"price_kind": status} if status else None)
    return None


def parse_poolstore(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[poolstore] Название товара не может быть пустым")
    response = requests.get(BASE + "/rezultatyi-poiska/", params={"query": query}, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml", parse_only=SoupStrainer("a", class_="search-link"))
    urls = {}
    pending = {}
    tokens = set(terms(query))
    requested = FILTER_TYPES & tokens
    models = {word for word in tokens if any(c.isdigit() for c in word) and any(c.isalpha() for c in word)}
    for link in soup.find_all("a", href=True):
        url = shop_url(BASE, link["href"], product=True)
        if not url or urlsplit(url).hostname != "pool-store.by":
            continue
        name = link.get_text(" ", strip=True)
        if matches_search(query, name, fuzzy_search, inaccuracy):
            urls[url] = None
            continue
        # A filter may be standalone equipment. Only shortlist candidates here.
        # save_offers checks the original query against confirmed detail fields.
        words = set(terms(name))
        if "фильтр" in words and not words & FILTER_TYPES and (
            models & words or (fuzzy_search and requested and matches_search(
                query, name, fuzzy_search, inaccuracy, extra=requested
            ))
        ):
            pending[url] = None
    urls.update(pending)
    offers = load_details(urls, product_offer, limit=10)
    saved = save_offers("poolstore", BASE, query, offers, fuzzy_search, inaccuracy)
    return PartialOffers(saved) if getattr(offers, "incomplete", False) else saved
