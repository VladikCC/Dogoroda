from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import re

from bs4 import BeautifulSoup
import requests

from ..core import HEADERS, shop_url
from ..matching import matches_search
from ..offers import Offer, PartialOffers, load_details, save_offers


BASE = "https://toolsbox.by"
DETAIL_LIMIT = 12


def load_page(url):
    response = requests.get(url, headers=HEADERS, timeout=8)
    response.raise_for_status()
    return BeautifulSoup(response.content, "lxml")


def load_offer(url):
    soup = load_page(url)
    price = soup.select_one(".item_current_price input[id^=price_]")
    title = soup.select_one("h1")
    if price is None or title is None:
        return None
    image = soup.select_one("a[data-gallery] img")
    return Offer(
        title.get_text(" ", strip=True),
        price.get("value"),
        url,
        image.get("src", "") if image else "",
        price["id"].removeprefix("price_"),
    )


def load_category(url):
    try:
        soup = load_page(url)
    except requests.RequestException:
        # The product-specific fallback below can still recover every item.
        return []
    offers = []
    for card in soup.select(".prod_plitki"):
        link = card.find_parent("a", href=True)
        title = card.select_one(".prod_title")
        price = card.select_one("input[id^=price_][id$=_arrFilter]:not([id^=price_old_])")
        if not (link and title and price):
            continue
        path = shop_url(BASE, link["href"], product=True, drop_query=True)
        image = card.select_one(".b_red1")
        picture = re.search(r"url\(([^)]+)\)", image.get("style", "")) if image else None
        if path:
            offers.append(Offer(
                title.get_text(" ", strip=True),
                price.get("value"),
                path,
                picture[1].strip(" '\"") if picture else "",
                price["id"].removeprefix("price_").removesuffix("_arrFilter"),
            ))
    return offers


def parse_toolsbox(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[toolsbox] Название товара не может быть пустым")
    response = requests.get(BASE + "/search/", params={"q": query}, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml")
    links = {}
    for link in soup.select('.search_title a[href^="/catalog/"]'):
        for date in link.select("small"):
            date.decompose()
        if matches_search(query, link.get_text(" ", strip=True), fuzzy_search, inaccuracy):
            url = shop_url(BASE, link["href"], product=True, drop_query=True)
            if url:
                links[url] = url.rstrip("/").rsplit("/", 1)[0] + "/"
        if len(links) > DETAIL_LIMIT:
            break

    incomplete = len(links) > DETAIL_LIMIT
    links = dict(list(links.items())[:DETAIL_LIMIT])
    if not links:
        return []
    groups = Counter(links.values())
    categories = [url for url, count in groups.items() if count > 1]
    with ThreadPoolExecutor(max_workers=4) as executor:
        priced = {offer.url: offer for rows in executor.map(load_category, categories) for offer in rows}
    missing = [url for url in links if url not in priced]
    details = load_details(missing, load_offer, limit=DETAIL_LIMIT)
    for offer in details:
        priced[offer.url] = offer
    offers = (priced[url] for url in links if url in priced)
    saved = save_offers("toolsbox", BASE, query, offers, fuzzy_search, inaccuracy)
    return PartialOffers(saved) if incomplete or getattr(details, "incomplete", False) else saved
