from functools import lru_cache, partial
import re
from time import monotonic

from bs4 import BeautifulSoup, SoupStrainer
import requests

from grouping.normalize import normalize_title
from ..core import HEADERS
from ..matching import matches_search
from ..offers import Offer, PartialOffers, get_json, parse_offer_feed


@lru_cache(maxsize=256)
def book_authors(path, title, interval):
    response = requests.get("https://oz.by" + path, headers=HEADERS, timeout=(2, 3), allow_redirects=False)
    if response.status_code != 200:
        return None
    soup = BeautifulSoup(response.content, "lxml", from_encoding="utf-8",
                         parse_only=SoupStrainer(["h1", "div"]))
    if not soup.h1 or normalize_title(soup.h1.get_text(" ", strip=True)) != normalize_title(title):
        return None
    return ", ".join(a.get_text(" ", strip=True) for a in
                     soup.select('.b-product-title__author a[href^="/people/"]'))


def oz_offers(base, query, *, fuzzy=True, inaccuracy=10):
    payload = get_json("GET", base + "/search/suggest", params={"term": query})
    offers = []
    remaining = 6
    deadline = monotonic() + 6
    incomplete = False
    for row in payload.get("products") or []:
        title, path = row.get("name"), row.get("url")
        if not title or not path:
            continue
        if (fuzzy and re.fullmatch(r"/books/more\d+\.html", path)
                and not matches_search(query, title, fuzzy, inaccuracy)):
            if remaining <= 0 or monotonic() >= deadline:
                incomplete = True
                continue
            remaining -= 1
            try:
                authors = book_authors(path, title, int(monotonic() // 900))
            except requests.RequestException:
                authors = None
            if authors is None:
                incomplete = True
            elif authors:
                title += " — " + authors
        offers.append(Offer(title, row.get("price"), path, row.get("image") or "", row.get("id")))
    return PartialOffers(offers) if incomplete else offers


def parse_oz(search_name, fuzzy_search=True, inaccuracy=10):
    loader = partial(oz_offers, fuzzy=fuzzy_search, inaccuracy=inaccuracy)
    return parse_offer_feed("oz", "https://oz.by", loader, search_name, fuzzy_search, inaccuracy)
