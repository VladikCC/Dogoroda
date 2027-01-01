import re
from urllib.parse import urljoin

import requests
from parsers.facts import names, product_facts
from parsers.matching import matches_search

from database.db_config import save_products


def parse_5element(search_name: str, fuzzy_search: bool = True, inaccuracy: int = 10):
    query = search_name.strip()
    if not query:
        raise ValueError('[5 элемент] Название товара не может быть пустым')
    response = requests.get('https://sort.diginetica.net/search', params={'apiKey': '08IE0509XQ', 'st': query, 'strategy': 'advanced_xname', 'fullData': 'true', 'size': 20}, timeout=30)
    response.raise_for_status()
    data = response.json()
    products = []
    for item in data['products']:
        if not item.get('id') or not item.get('name') or not item.get('link_url') or item.get('price') is None:
            continue
        if not matches_search(query, item['name'], fuzzy_search, inaccuracy):
            continue
        if re.fullmatch(r'[+-]?0+(?:[.,]0+)?', str(item['price']).strip().replace(' ', '')):
            continue

        attrs = item.get('attributes') or {}
        codes = attrs.get('vendorcode') if isinstance(attrs, dict) else None
        # The feed does not guarantee that vendorcode identifies a manufacturer variant.
        code = codes[0] if isinstance(codes, list) and len(codes) == 1 else None
        facts = product_facts(brand=item.get('brand'), categories=names(item.get('categories')),
                              manufacturer_code=code)
        products.append(dict(facts=facts, shop_product_id=str(item['id']), title=item['name'], price=str(item['price']), product_url=urljoin('https://5element.by', item['link_url']), img_url=item.get('image_url'), shop_name='5element', currency='BYN'))
    return save_products(products)
