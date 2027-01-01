from functools import partial

import re

import requests
from bs4 import BeautifulSoup

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


def sigmafoto_offers(base, query):
    response = requests.get(base + "/search/", params={"filter_name": query}, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml")
    for card in soup.select(".product-grid > div"):
        title = card.select_one(".name a")
        price = card.select_one(".price-new") or card.select_one(".price")
        if title is None or price is None:
            continue
        facts = {}
        stock = card.select_one('.stock_status_my')
        label = stock.get_text(' ', strip=True).partition(':')[-1].strip() if stock else ''
        if label.casefold() == 'нет в наличии':
            continue
        if label.casefold() == 'под заказ':
            facts['price_kind'] = 'on_order'
        if label.startswith('Для '):
            if ',' in label:
                facts['variant_scope'] = 'multiple'
            else:
                facts['attributes'] = {'mount': label[4:]}
        description = card.select_one('.description')
        if description:
            text = description.get_text(' ', strip=True).casefold()
            if re.match(r'^(?:макролинза|аккумулятор|адаптер)\b|^[^-]{1,60}(?:-\w+)?\s+[-–—]\s*(?:аккумуляторная батарея|адаптер)\b', text):
                facts['catalog_role'] = 'accessory'
            elif re.search(r'\bуслугу?\b', text[:80]):
                continue
        amount = price.get_text(" ", strip=True).removesuffix("б/руб.").strip()
        image = card.select_one(".image img")
        yield Offer(title.get_text(" ", strip=True), amount, title.get("href"), image.get("src", "") if image else "", facts=facts or None)


parse_sigmafoto = partial(parse_offer_feed, "sigmafoto", "https://sigma-foto.by", sigmafoto_offers)
