from collections import defaultdict
import re
from urllib.parse import quote, urljoin, urlparse, parse_qs

import requests
from grouping.normalize import BRANDS, normalize_title
from parsers.matching import matches_search
from bs4 import BeautifulSoup

from database.db_config import save_products


def description_brand(card, title):
    # Accept only the same model title with one additional brand in it.
    words = normalize_title(title).split()
    if any(w in BRANDS for w in words) or not any(
            len(w) >= 5 and re.search(r'[a-z]', w) and re.search(r'\d', w) for w in words):
        return None
    for cell in card.select('.ModelList__DescBlock td'):
        text = normalize_title(cell.get_text(' ', strip=True)).removeprefix('купить ')
        prefix = text.split()[:len(words) + 1]
        for i, word in enumerate(prefix):
            if word in BRANDS and prefix[:i] + prefix[i + 1:] == words:
                return BRANDS[word]
    return None


def parse_shopby(search_name: str, fuzzy_search: bool = True, inaccuracy: int = 10):
    query = search_name.strip()
    if not query:
        raise ValueError('[Shop.by] Название товара не может быть пустым')
    base = 'https://shop.by'
    response = requests.get(base + '/find/', params={'findtext': query}, headers={'User-Agent': 'Mozilla/5.0'}, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'lxml')
    products = []
    destinations = defaultdict(set)
    candidates = []
    for card in soup.select('.ModelList__DescModelBlock'):
        link = card.select_one('a.ShopItemList__ViewProduct[href]')
        price = card.select_one('.PriceBlock__PriceFirst span')
        if not link or not price:
            continue
        href = urljoin(base, link['href'])
        url = parse_qs(urlparse(href).query).get('url', [href])[0]
        title = link.get_text(' ', strip=True)
        destinations[url].add(normalize_title(title))
        candidates.append((card, link, price, url, title))

    for card, link, price, url, title in candidates:
        container = card.find_parent(class_=['ModelList__ModelContentBlock', 'ModelList__Item'])
        image = container.select_one('.ModelList__LinkModel img') if container else None
        if container and not image:
            image = container.select_one('img')
        image_url = (image.get('data-src') or image.get('src')) if image else None
        brand = description_brand(card, title)
        if not matches_search(query, title, fuzzy_search, inaccuracy, extra=(brand,) if brand else ()):
            continue
        if re.fullmatch(r'[+-]?0+(?:[.,]0+)?', str(price.get_text(strip=True)).strip().replace(' ', '')):
            continue

        facts = {'brand': brand} if brand else {}
        # The seller may reuse even the redirect URL for several colours.
        # Disambiguate the DB key by listing ID, keeping the real outbound URL.
        if len(destinations[url]) > 1:
            facts['variant_scope'] = 'multiple'
            facts['destination'] = url
            key = link.get('data-id') or normalize_title(title)
            url += '#shopby-' + quote(key, safe='')
        products.append(dict(shop_product_id=link.get('data-id') or url, title=title,
                             price=price.get_text(strip=True).replace(' ', '').replace(',', '.'),
                             product_url=url, img_url=urljoin(base, image_url) if image_url else None,
                             shop_name='shop.by', currency='BYN', facts=facts or None))
    return save_products(products)
