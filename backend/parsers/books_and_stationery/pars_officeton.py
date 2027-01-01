from functools import partial
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup, Comment

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


def full_price(card, selector):
    for line in card.select(selector):
        text = line.get_text(" ", strip=True)
        if text.startswith("Цена с НДС:"):
            return text.removeprefix("Цена с НДС:")
    return None


def officeton_offers(base, query):
    response = requests.get(base + "/search/", params={"q": query}, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml")
    for card in soup.select(".p-card-tile"):
        link = card.select_one("a.title-wrap__ttl")
        if link is None:
            continue
        image = card.select_one("img.prod-pic__image-main")
        yield Offer(
            link.get_text(" ", strip=True), full_price(card, ".prod-price-drop__line"), link.get("href"),
            (image.get("data-original") or image.get("src", "")) if image else "",
        )

    for group in soup.select(".group-section:has(.js-lazy-table-list)"):
        title = group.select_one(".ttl-txt")
        table = group.select_one(".js-lazy-table-list")
        if title is None or table is None:
            continue
        markup = table.find(string=lambda value: isinstance(value, Comment))
        if not markup:
            continue
        for row in BeautifulSoup(markup, "lxml").select("tr[data-item]"):
            link = row.select_one("a.pic-link")
            if link is None or not link.get("href"):
                continue
            image = link.select_one("img")
            yield Offer(
                title.get_text(" ", strip=True), full_price(row, ".prod-card-table-price-cell .line"),
                urljoin(response.url, link["href"]), (image.get("data-original") or image.get("src", "")) if image else "", row["data-item"],
            )


parse_officeton = partial(parse_offer_feed, "officeton", "https://www.officeton.by", officeton_offers)
