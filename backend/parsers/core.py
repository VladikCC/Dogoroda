import re
from concurrent.futures import ThreadPoolExecutor
import random
import time
from dataclasses import dataclass
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit

from bs4 import BeautifulSoup, SoupStrainer
import requests

from database.db_config import SessionLocal, Product, save_products
from parsers.matching import matches_search


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;"
        "q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8"
    ),
    "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    "Cache-Control": "max-age=0",
    "Connection": "keep-alive",
}


SHOPS_CONFIG = {
    "21vek": {
        "item_selector": "div[data-code], [class*='cr-item'], dl.cr-item",
        "title_selector": (
            "a[href*='mobile_phones'], "
            "a[class*='title'], h3, .j-item-title"
        ),
        "price_selector": (
            "[class*='price'], span[class*='price'], .g-price, b"
        ),
        "img_selector": "img",
        "id_attr": "data-code",
    },
}


def get_soup(url: str):
    try:
        response = requests.get(
            url,
            headers=HEADERS,
            timeout=10,
        )

        if response.status_code == 200:
            return BeautifulSoup(response.text, "lxml")

        print(
            f"[Core] Error downloading {url}: "
            f"Status code {response.status_code}"
        )
        return None

    except Exception as error:
        print(
            f"[Core] Request exception for {url}: {error}"
        )
        return None


def save_or_update_product(product_data: dict):

    db = SessionLocal()

    try:
        existing = (
            db.query(Product)
            .filter(
                Product.product_url
                == product_data["product_url"]
            )
            .first()
        )

        if existing:
            existing.shop_product_id = (
                product_data.get("shop_product_id")
            )
            existing.title = product_data["title"]
            existing.price = product_data["price"]
            existing.img_url = product_data.get("img_url")
            existing.shop_name = product_data["shop_name"]

            if hasattr(existing, "currency"):
                existing.currency = product_data.get(
                    "currency",
                    "BYN",
                )

            print(
                f"[DB] Updated: "
                f"{product_data['title']} -> "
                f"{product_data['price']} "
                f"{product_data.get('currency', 'BYN')}"
            )

        else:
            product_kwargs = {
                "shop_product_id": (
                    product_data.get("shop_product_id")
                ),
                "title": product_data["title"],
                "price": product_data["price"],
                "product_url": product_data["product_url"],
                "img_url": product_data.get("img_url"),
                "shop_name": product_data["shop_name"],
            }

            if hasattr(Product, "currency"):
                product_kwargs["currency"] = product_data.get(
                    "currency",
                    "BYN",
                )

            new_product = Product(**product_kwargs)

            db.add(new_product)

            print(
                f"[DB] Added: "
                f"{product_data['title']}"
            )

        db.commit()

    except Exception as error:
        db.rollback()

        print(
            f"[DB] Error saving item to database: "
            f"{error}"
        )

        raise

    finally:
        db.close()


def universal_shop_parser(
    shop_name: str,
    url: str,
    base_domain: str = "",
):
  
    if shop_name not in SHOPS_CONFIG:
        print(
            f"[Core] Конфигурация для магазина "
            f"{shop_name} не найдена!"
        )
        return

    print(
        f"[Core] Запуск универсального "
        f"парсера для: {shop_name}"
    )

    soup = get_soup(url)

    if not soup:
        return

    cfg = SHOPS_CONFIG[shop_name]

    items = soup.select(
        cfg["item_selector"]
    )

    print(
        f"[Core] Найдено товаров "
        f"на странице {shop_name}: "
        f"{len(items)}"
    )

    for item in items:

        try:
            delay = random.uniform(
                0.3,
                1.5,
            )
            time.sleep(delay)

            title_element = item.select_one(
                cfg["title_selector"]
            )

            if not title_element:
                continue

            title = title_element.text.strip()

            product_url = (
                title_element.get("href")
                or (
                    title_element.find("a")
                    and title_element.find("a").get("href")
                )
            )

            if not product_url:
                product_url = (
                    item.get("href")
                    or (
                        item.find("a")
                        and item.find("a").get("href")
                    )
                )

            if not product_url:
                continue

            if (
                base_domain
                and not product_url.startswith("http")
            ):
                product_url = (
                    base_domain
                    + product_url
                )

            price_element = item.select_one(
                cfg["price_selector"]
            )

            if not price_element:
                continue

            price_raw = price_element.text.strip()

            price_clean = re.sub(
                r"[^\d.,]",
                "",
                price_raw,
            )

            price_clean = (
                "".join(price_clean.split())
                .replace(",", ".")
            )

            if not price_clean:
                continue

            try:
                price = float(price_clean)

            except ValueError:

                price_only_digits = re.sub(
                    r"[^\d]",
                    "",
                    price_raw,
                )

                if len(price_only_digits) > 2:
                    price = float(price_only_digits[:-2] + "." + price_only_digits[-2:])
                else:
                    continue

            img_element = item.select_one(
                cfg["img_selector"]
            )

            img_url = (
                img_element["src"]
                if img_element
                and img_element.has_attr("src")
                else None
            )

            shop_product_id = (
                item.get(cfg["id_attr"])
                or item.get("id")
            )

            product_data = {
                "shop_product_id": (
                    str(shop_product_id)
                    if shop_product_id
                    else None
                ),
                "title": title,
                "price": price,
                "product_url": product_url,
                "img_url": img_url,
                "shop_name": shop_name,
                "currency": "BYN",
            }

            save_or_update_product(
                product_data
            )

        except Exception as error:

            print(
                f"[Core] КРИТИЧЕСКАЯ ОШИБКА "
                f"в карточке: {error}"
            )

            import traceback

            traceback.print_exc()

            continue


@dataclass(frozen=True)
class HtmlSearch:
    url: str
    query_param: str
    cards: str
    title_link: str
    prices: str | tuple[str, ...]
    image: str = "img"
    params: tuple[tuple[str, str], ...] = ()
    method: str = "GET"
    title_text: str | tuple[str, ...] | None = None
    title_attr: str | None = None
    price_attr: str | None = None
    split_cents: bool = False
    cents_selector: str = "sup, sub"
    ignore_price: str = "del, s"
    background_image: bool = False
    price_prefix: str = ""
    drop_query: bool = False
    query_encoding: str | None = None
    card_class: str | None = None
    detail_image: str | None = None
    detail_prefixes: tuple[str, ...] = ()


def normalize_byn_price(value: str) -> str | None:
    value = re.sub(r"^от\s*:?\s*", "", value.strip(), flags=re.IGNORECASE)
    value = re.sub(
        r"\s*(?:BYN|Br|(?:бел\.?\s*)?руб\.?|р\.?|Ҕ|ƃ)\s*(?:/\s*шт\.?)?\s*$",
        "",
        value,
        flags=re.IGNORECASE,
    )
    value = re.sub(r"р\.\s*(\d{2})\s*к\.$", r".\1", value)
    value = " ".join(value.split())
    parts = re.fullmatch(r"(\d{1,3}(?:[., ]\d{3})+|\d+)(?:\s*[.,]\s*(\d{1,2}))?", value)
    if not parts:
        return None
    integer, fraction = parts.groups()
    price = re.sub(r"[., ]", "", integer)
    if fraction:
        price += "." + fraction
    return price if price.strip("0.") else None


def shop_url(base: str, raw_url: str, *, product: bool = False, drop_query: bool = False) -> str | None:
    raw_url = raw_url.strip()
    if not raw_url or raw_url.startswith("#"):
        return None
    try:
        parts = urlsplit(urljoin(base, raw_url))
    except ValueError:
        return None
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username:
        return None
    if not product:
        return parts.geturl()
    if drop_query:
        return parts._replace(query="", fragment="").geturl()
    tracking = {"search", "filter_name", "token", "tracking"}
    params = [
        (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if key not in tracking and not key.startswith("utm_")
    ]
    return parts._replace(query=urlencode(params), fragment="").geturl()


def html_search_price(card, shop: HtmlSearch) -> str | None:
    selectors = (shop.prices,) if isinstance(shop.prices, str) else shop.prices
    for selector in selectors:
        element = card if selector == ":scope" else card.select_one(selector)
        if element is None:
            continue
        for old_price in element.select(shop.ignore_price):
            old_price.decompose()
        if shop.price_attr:
            raw = element.get(shop.price_attr, "")
        elif element.has_attr("content"):
            raw = element["content"]
        elif shop.split_cents and (cents := element.select_one(shop.cents_selector)):
            fraction = cents.get_text(strip=True)
            cents.replace_with("." + fraction)
            raw = re.sub(r"[.,]\s*\.(?=\d)", ".", element.get_text(" ", strip=True))
        else:
            raw = element.get_text(" ", strip=True)

        price = normalize_byn_price(raw.strip().removeprefix(shop.price_prefix))
        if price is not None:
            return price
    return None


def parse_html_shop(
    shop_id: str,
    shop: HtmlSearch,
    search_name: str,
    fuzzy_search: bool = True,
    inaccuracy: int = 10,
    *,
    session=None,
):
    query = search_name.strip()
    if not query:
        raise ValueError(f"[{shop_id}] Название товара не может быть пустым")

    try:
        search_term = query.encode(shop.query_encoding) if shop.query_encoding else query
    except UnicodeEncodeError:
        return []
    fields = {**dict(shop.params), shop.query_param: search_term}
    payload = {"data": fields} if shop.method == "POST" else {"params": fields}
    client = session if session is not None else requests
    response = client.request(shop.method, shop.url, headers=HEADERS, timeout=10, **payload)
    response.raise_for_status()
    content_type = response.headers.get("Content-Type", "")
    encoding = response.encoding if "charset=" in content_type.lower() else None
    parse_only = None
    if shop.card_class:
        parse_only = SoupStrainer(class_=lambda value: value and shop.card_class in value.split())
    soup = BeautifulSoup(response.content, "lxml", from_encoding=encoding, parse_only=parse_only)

    return save_html_search_results(shop_id, shop, query, soup, response.url, fuzzy_search, inaccuracy)


def detail_photo(url, selector):
    # Only follow explicitly configured product paths, never off-site redirects.
    try:
        response = requests.get(url, headers=HEADERS, timeout=(3, 6), allow_redirects=False)
        response.raise_for_status()
    except requests.RequestException:
        return None
    if response.status_code != 200:
        return None
    soup = BeautifulSoup(response.content, "lxml", parse_only=SoupStrainer("meta" if selector.startswith("meta") else "div"))
    image = soup.select_one(selector)
    if image:
        return shop_url(url, image.get("content") or image.get("src") or "")
    return None


def save_html_search_results(shop_id, shop, query, soup, base, fuzzy_search, inaccuracy):
    products = html_search_products(shop_id, shop, query, soup, base, fuzzy_search, inaccuracy)
    if shop.detail_image:
        missing = [row for row in products if not row["img_url"]
                   and row["product_url"].startswith(shop.detail_prefixes)]
        if missing:
            with ThreadPoolExecutor(max_workers=4) as pool:
                photos = pool.map(lambda row: detail_photo(row["product_url"], shop.detail_image), missing)
                for row, photo in zip(missing, photos):
                    row["img_url"] = photo
    return save_products(products)


def html_search_products(shop_id, shop, query, soup, base, fuzzy_search, inaccuracy):
    products = []
    seen = set()
    for card in soup.select(shop.cards):
        link = card if shop.title_link == ":scope" else card.select_one(shop.title_link)
        if link is None:
            continue
        if isinstance(shop.title_text, tuple):
            title_elements = [card.select_one(selector) for selector in shop.title_text]
        else:
            title_elements = [card.select_one(shop.title_text) if shop.title_text else link]
        title = " ".join(
            element.get(shop.title_attr, "") if shop.title_attr else element.get_text(" ", strip=True)
            for element in title_elements
            if element is not None
        )
        title = title.strip()
        if not title or not matches_search(query, title, fuzzy_search, inaccuracy):
            continue
        url = shop_url(base, link.get("href", ""), product=True, drop_query=shop.drop_query)
        if not url or url in seen:
            continue
        price = html_search_price(card, shop)
        if price is None:
            continue

        image = card.select_one(shop.image)
        image_url = None
        if image is not None:
            if shop.background_image:
                match = re.search(r"url\(([^)]+)\)", image.get("style", ""))
                if match:
                    image_url = shop_url(base, match[1].strip(" '\""))
            for attribute in ("data-src", "data-original", "data-lazy-src", "data-lazyload-src", "data-echo", "data-bg", "src"):
                if image_url:
                    break
                image_url = shop_url(base, image.get(attribute, ""))

        seen.add(url)
        products.append(dict(
            shop_product_id=url,
            title=title,
            price=price,
            product_url=url,
            img_url=image_url,
            shop_name=shop_id,
            currency="BYN",
        ))
    return products


def html_fragment(shop_id, query, config, content, fuzzy_search, inaccuracy):
    soup = BeautifulSoup(content, "lxml")
    return save_html_search_results(shop_id, config, query, soup, config.url, fuzzy_search, inaccuracy)
