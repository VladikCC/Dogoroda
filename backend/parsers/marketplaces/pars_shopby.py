import re
from urllib.parse import urljoin, urlparse, parse_qs

import requests
from parsers.matching import matches_search
from bs4 import BeautifulSoup

from database.db_config import save_products


def parse_shopby(search_name: str, fuzzy_search: bool = True, inaccuracy: int = 10):
    query = search_name.strip()
    if not query:
        raise ValueError('[Shop.by] Название товара не может быть пустым')
    base = 'https://shop.by'
    response = requests.get(base + '/find/', params={'findtext': query}, headers={'User-Agent': 'Mozilla/5.0'}, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'lxml')
    products = []
    for card in soup.select('.ModelList__DescModelBlock'):
        link = card.select_one('a.ShopItemList__ViewProduct[href]')
        price = card.select_one('.PriceBlock__PriceFirst span')
        if not link or not price:
            continue
        href = urljoin(base, link['href'])
        url = parse_qs(urlparse(href).query).get('url', [href])[0]
        container = card.find_parent(class_=['ModelList__ModelContentBlock', 'ModelList__Item'])
        image = container.select_one('.ModelList__LinkModel img') if container else None
        if container and not image:
            image = container.select_one('img')
        image_url = (image.get('data-src') or image.get('src')) if image else None
        if not matches_search(query, link.get_text(' ', strip=True), fuzzy_search, inaccuracy):
            continue
        if re.fullmatch(r'[+-]?0+(?:[.,]0+)?', str(price.get_text(strip=True)).strip().replace(' ', '')):
            continue

        products.append(dict(shop_product_id=link.get('data-id') or url, title=link.get_text(' ', strip=True), price=price.get_text(strip=True).replace(' ', '').replace(',', '.'), product_url=url, img_url=urljoin(base, image_url) if image_url else None, shop_name='shop.by', currency='BYN'))
    return save_products(products)
