import hashlib
import re

import requests
from parsers.matching import matches_search
from parsers.core import normalize_byn_price, price_facts, shop_url
from bs4 import BeautifulSoup

from database.db_config import init_db, save_products

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;"
        "q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8"
    ),
}


def get_soup(url: str):
    response = requests.get(
        url,
        headers=HEADERS,
        timeout=30,
    )

    response.raise_for_status()

    return BeautifulSoup(
        response.text,
        "lxml",
    )


def catalog_category(product):
    node = product.select_one('a.prod__cat')
    category = node.get_text(' ', strip=True) if node else ''
    if category == 'Оборудование Wi-Fi и Bluetooth':
        info = product.select_one('.prod__info')
        return 'Роутер' if info and 'маршрутизатор' in info.get_text().lower() else ''
    return category


def catalog_price_kind(title, category, price_element, href):
    if not price_element.get('data-url-offers'):
        return 'from'
    if 'phone.1k.by/mobile/' in href:
        pairs = re.findall(r'\b\d{1,3}\s*(?:gb|гб)?\s*/\s*\d{2,4}\s*(?:gb|гб|tb|тб)\b', title, re.I)
        iphone = re.search(r'\biphone\s+\d+', title, re.I)
        sizes = re.findall(r'\b\d+\s*(?:gb|гб|tb|тб)\b', title, re.I)
        if len(pairs) == 1 or (iphone and len(sizes) == 1):
            return 'catalog_min'
    # These catalogs aggregate sellers of a named model. A category alone
    # (or a range for configurable furniture) does not identify a variant.
    if category in {'Наушники и гарнитуры', 'Холодильники', 'Встраиваемые духовые шкафы',
                    'Фены', 'Роутер', 'Видеокарты'} and re.search(r'\d{2}', title):
        return 'catalog_min'
    return 'from'


def parse_1k(search_name: str, fuzzy_search: bool = True, inaccuracy: int = 10):
    saved_products = []
    
    search_name = search_name.strip()

    if not search_name:
        raise ValueError(
            "[1k] Название товара не может быть пустым"
        )

    url = (
        "https://1k.by/products/search?s_keywords="
        f"{requests.utils.quote(search_name)}"
    )

    print("[1k]", f"Searching: {search_name}")
    print("[1k]", f"URL: {url}")

    soup = get_soup(url)

    products = soup.find_all(
        "div",
        {"class": "prod"},
    )

    if not products:
        raise RuntimeError(
            "Not found"
        )

    for product in products:
        link = product.find("a", class_="prod__link")
        if link is None:
            continue
        title = link.get_text(strip=True)
        if not title:
            print(
            "[1k]",
                "Пропускаем товар: "
                "нет названия"
            )
            continue

        category = catalog_category(product)
        if not matches_search(search_name, title, fuzzy_search, inaccuracy, category=category):
            print("[1k]", f"Пропускаем {title}: нет '{search_name}' в названии")
            continue

        price_element = product.find("span", class_="money__val")
        price = price_element.get_text() if price_element else None

        if price is None:
            print(
            "[1k]",
                f"Пропускаем {title}: "
                "нет цены"
            )
            continue

        bounds = re.split(r"\s*[–—-]\s*", price, maxsplit=1)
        price = normalize_byn_price(bounds[0])
        product_url = shop_url(url, link.get("href") or "", product=True)
        if price is None or not product_url:
            continue
        facts = price_facts(bounds[0])
        if category:
            facts["category"] = category
        if len(bounds) == 2:
            facts["price_kind"] = catalog_price_kind(title, category, price_element, product_url)
        image = product.find("img")
        img_url = image.get("src") if image else None
        shop_id = hashlib.sha256(product_url.encode("utf-8")).hexdigest()

        saved_products.append({
            "shop_product_id": shop_id,
            "title": title,
            "price": price,
            "product_url": product_url,
            "img_url": img_url,
            "shop_name": "1k",
            "currency": "BYN",
            "facts": facts or None,
        })

    return save_products(saved_products)


if __name__ == "__main__":

    init_db()

    name = input("name: ")

    products = parse_1k(name)
    print(
            "[1k]",
        f"Saved to database: "
        f"{len(products)} products"
    )
