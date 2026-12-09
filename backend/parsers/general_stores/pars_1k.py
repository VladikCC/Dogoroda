import hashlib
import re

import requests
from parsers.matching import matches_search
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
        {"class": "prod prod--toggle"},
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

        if not matches_search(search_name, title, fuzzy_search, inaccuracy):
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

        price = price.split(" – ")[0]

        product_link = product.find("a", href=True)
        product_url = product_link.get("href") if product_link else None
        if not product_url:
            continue
        image = product.find("img")
        img_url = image.get("src") if image else None
        shop_id = hashlib.sha256(
            url.encode("utf-8")
        ).hexdigest()

        if re.fullmatch(r'[+-]?0+(?:[.,]0+)?', str(price).strip().replace(' ', '')):
            continue

        saved_products.append({
            "shop_product_id": shop_id,
            "title": title,
            "price": price,
            "product_url": product_url,
            "img_url": img_url,
            "shop_name": "1k",
            "currency": "BYN",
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
