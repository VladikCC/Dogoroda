from urllib.parse import quote, urljoin

import requests
from parsers.core import normalize_byn_price
from parsers.matching import matches_search
from bs4 import BeautifulSoup

from database.db_config import save_products


def parse_silaby(search_name: str, fuzzy_search: bool = True, inaccuracy: int = 10):
    query = search_name.strip()
    if not query:
        raise ValueError('[Sila.by] Название товара не может быть пустым')
    base = 'https://sila.by'
    # Encoded slashes in path components return 404. Fetch the model family
    # and keep the original regional suffix in the local comparison.
    term = max(query.split('/'), key=len).strip()
    if not term:
        return []
    response = requests.get(base + '/search/' + quote(term.replace(' ', '_'), safe=''),
                            headers={'User-Agent': 'Mozilla/5.0'}, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, 'lxml')
    products = []
    for card in soup.select('.tov_prew_search'):
        link = card.select_one('a[href]:has(img)')
        price = card.select_one('.price')
        if not link or not price:
            continue
        image = link.select_one('img')
        for old in price.select('s, del'):
            old.decompose()
        value = normalize_byn_price(price.get_text('', strip=True))
        if not value:
            continue
        url = urljoin(base, link['href'])
        if not matches_search(query, image.get('alt') or link.get_text(' ', strip=True), fuzzy_search, inaccuracy):
            continue

        products.append(dict(shop_product_id=card.get('data-idabc') or url, title=image.get('alt') or link.get_text(' ', strip=True), price=value, product_url=url, img_url=urljoin(base, image.get('src')) if image.get('src') else None, shop_name='sila.by', currency='BYN'))
    return save_products(products)
