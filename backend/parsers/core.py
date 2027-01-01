import re
from concurrent.futures import ThreadPoolExecutor
import random
import time
from dataclasses import dataclass
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit

from bs4 import BeautifulSoup, SoupStrainer
import requests

from database.db_config import SessionLocal, Product, save_products
from grouping.normalize import BRANDS, normalize_title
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
    path_categories: tuple[tuple[str, str], ...] = ()
    inline_title: bool = False
    condition: str | None = None
    invalid_price_label: str | None = None
    author_selector: str | None = None
    catalog_brand: str | None = None
    tag_selector: str | None = None
    implicit_page_query: bool = False
    catalog_redirect: bool = False
    brand_selector: str | None = None
    page_limit: int | None = None
    reference_pattern: re.Pattern | None = None
    category_type: tuple[str, tuple[tuple[str, str], ...]] | None = None


def normalize_byn_price(value: str) -> str | None:
    value = re.sub(r"\s*\((?:шт|уп)[.,]?\)\s*$", "", value, flags=re.I)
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


def price_facts(raw):
    facts = {}
    if re.match(r"^\s*от(?=\s|:|\d)", raw, re.I):
        facts["price_kind"] = "from"
    if re.search(r"/\s*шт\.?\s*$", raw, re.I):
        facts["sell_unit"] = "шт"
    if unit := re.search(r"\((шт|уп)[.,]?\)\s*$", raw, re.I):
        facts["sell_unit"] = unit[1].lower()
    return facts


def html_search_price(card, shop: HtmlSearch, facts=None) -> str | None:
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

        cleaned = raw.strip().removeprefix(shop.price_prefix)
        on_order = re.fullmatch(r"(\d.*?)\s+под\s+заказ", cleaned, re.I)
        if on_order:
            cleaned = on_order[1]
        price = normalize_byn_price(cleaned)
        if price is not None:
            if facts is not None:
                facts.update(price_facts(raw))
                facts.update(price_facts(cleaned))
                if on_order:
                    facts["price_kind"] = "on_order"
                if element.has_attr("content") or shop.price_attr:
                    facts.update(price_facts(element.get_text(" ", strip=True)))
            return price
    return None


PAGE_KEY = re.compile(r"(?:page|p|PAGEN_\d+)", re.I)


def redirected_catalog(shop, current):
    return (shop.catalog_redirect and current[:2] == urlsplit(shop.url)[:2]
            and current.path.startswith('/catalog/'))


def listing_pages(soup, base, shop, query):
    # Take only the page number field from a link to this search. Never
    # forward link URLs, arbitrary parameters or changed filters to requests.
    current = urlsplit(base)
    for link in soup.find_all("a", href=True):
        href = link["href"]
        if not re.search(r"[?&](?:p|page|PAGEN_\d+)=", href, re.I):
            continue
        try:
            target = urlsplit(urljoin(base, href))
            fields = parse_qsl(target.query, encoding=shop.query_encoding or "utf-8", keep_blank_values=True)
        except ValueError:
            continue
        if target[:2] != current[:2] or len(fields) != len(dict(fields)):
            continue
        if target.path != current.path and not (
                current.path == '/' and target.path == '/index.php'
                and dict(shop.params).get('dispatch') == 'products.search'):
            continue
        args = dict(fields)
        implicit = shop.implicit_page_query or redirected_catalog(shop, current)
        if args.pop(shop.query_param, query if implicit else None) != query:
            continue
        if any(args.pop(k, v) != v for k, v in shop.params):
            continue
        args.pop("ncc", None)  # Bitrix cache flag, never sent back.
        args.pop("sort_type", None)  # Keep the original search's order.
        if len(args) == 1:
            key, value = args.popitem()
            if PAGE_KEY.fullmatch(key) and re.fullmatch(r"[1-9][0-9]{0,8}", value):
                yield key, int(value)


def next_page_key(soup, base, shop, query, number):
    return next((key for key, page in listing_pages(soup, base, shop, query) if page == number), None)


def parse_html_shop(
    shop_id: str,
    shop: HtmlSearch,
    search_name: str,
    fuzzy_search: bool = True,
    inaccuracy: int = 10,
    *,
    session=None,
    prepare_cards=None,
    refine_products=None,
    candidate_filter=None,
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
    endpoint = shop.url
    deadline = time.monotonic() + 16
    products = {}
    seen_pages = set()
    partial = False
    number = 1
    while True:
        try:
            response = client.request(shop.method, endpoint, headers=HEADERS, timeout=10 if number == 1 else 5, **payload)
            response.raise_for_status()
        except requests.RequestException:
            if number == 1:
                raise
            partial = True
            break
        content_type = response.headers.get("Content-Type", "")
        encoding = response.encoding if "charset=" in content_type.lower() else None
        has_pager = shop.method == "GET" and re.search(rb"[?&](?:amp;)?(?:p|page|PAGEN_\d+)=", response.content, re.I)
        parse_only = None
        if shop.card_class and not has_pager:
            parse_only = SoupStrainer(class_=lambda value: value and shop.card_class in value.split())
        soup = BeautifulSoup(response.content, "lxml", from_encoding=encoding, parse_only=parse_only)
        key = next_page_key(soup, response.url, shop, query, number + 1) if has_pager else None
        if key or number > 1:
            links = frozenset(link.get("href") for card in soup.select(shop.cards)
                              if (link := card if shop.title_link == ":scope" else card.select_one(shop.title_link)))
            if not links or links in seen_pages:
                partial = True
                break
            seen_pages.add(links)

        if prepare_cards and prepare_cards(soup, query, fuzzy_search, inaccuracy) is False:
            partial = True
        for row in html_search_products(shop_id, shop, query, soup, response.url, fuzzy_search, inaccuracy,
                                        candidate_filter=candidate_filter):
            products.setdefault(row["shop_product_id"], row)
        if not key:
            # Include disabled cards when checking a storefront's result cap.
            if shop.page_limit:
                cards = (soup.find_all(class_=shop.card_class, limit=shop.page_limit)
                         if shop.card_class else soup.select(shop.cards))
                partial |= len(cards) >= shop.page_limit
            break
        # Detail lookups have their own request budget. Do not multiply it per page.
        if number >= 6 or time.monotonic() >= deadline or prepare_cards or shop.detail_image:
            partial = True
            break
        # Some search engines redirect to the catalog and drop additional
        # arguments. Reuse that same-origin path, never a link from the DOM.
        current = urlsplit(response.url)
        if number == 1 and redirected_catalog(shop, current):
            endpoint = current._replace(query='', fragment='').geturl()
            if shop.query_param not in dict(parse_qsl(current.query)):
                fields = dict(shop.params)
        number += 1
        payload = {"params": {**fields, key: number}}
        time.sleep(0.5)

    rows = list(products.values())
    if refine_products and refine_products(rows, query, fuzzy_search, inaccuracy) is False:
        partial = True
    saved = save_html_products(shop, rows)
    if partial:
        from .offers import PartialOffers
        return PartialOffers(saved)
    return saved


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
    return save_html_products(shop, products)


def save_html_products(shop, products):
    if shop.detail_image:
        missing = [row for row in products if not row["img_url"]
                   and row["product_url"].startswith(shop.detail_prefixes)]
        if missing:
            with ThreadPoolExecutor(max_workers=4) as pool:
                photos = pool.map(lambda row: detail_photo(row["product_url"], shop.detail_image), missing)
                for row, photo in zip(missing, photos):
                    row["img_url"] = photo
    return save_products(products)


def html_title_text(element, shop: HtmlSearch):
    if shop.title_attr:
        return element.get(shop.title_attr, "")
    if shop.inline_title:
        return element.get_text().strip()
    return element.get_text(" ", strip=True)


STOCK_LABEL = re.compile(
    r"^(?:товар(?:а)? временно |товар доступен\s+|сделать\s+)?"
    r"((?:наличие:?\s+уточн(?:ите|яйте)|уточн(?:ить|ите) наличие)(?: у менеджера)?[.!]?$|"
    r"отсутствует(?=[.!]?$)|закончился(?=[.!]?$)|уведомить о наличии|нет в продаже|(?:наличие:\s*)?"
    r"(снят с производства|товар закончился|нет на складе|нет в наличии|под заказ|"
    r"предзаказ|скоро в наличии|в наличии|сообщить о поступлении))(?=\b|$)", re.I)


def listing_status(card):
    """Only visible status labels count. In Bitrix cards all states may be in the DOM."""
    labels = set()
    for text in card.stripped_strings:
        if STOCK_LABEL.match(text):
            break
    else:
        return ''
    for node in card.find_all(string=True):
        label = STOCK_LABEL.match(node.strip())
        if not label or node.parent.name in {'script', 'style', 'template'}:
            continue
        for parent in node.parents:
            if parent is card:
                labels.add((label[2] or label[1]).casefold())
                break
            if (parent.has_attr('hidden') or parent.name == 'template' or
                    'hidden' in parent.get('class', ()) or
                    re.search(r'display\s*:\s*none|visibility\s*:\s*hidden', parent.get('style', ''), re.I)):
                break
    if 'снят с производства' in labels:
        return 'unavailable'
    if labels & {'предзаказ', 'под заказ', 'скоро в наличии'}:
        return 'on_order'
    if any('уточн' in label for label in labels):
        return 'check_stock'
    if labels & {'отсутствует', 'нет в продаже', 'нет в наличии', 'нет на складе', 'товар закончился',
                 'закончился', 'уведомить о наличии', 'сообщить о поступлении'}:
        return 'check_stock' if 'в наличии' in labels else 'unavailable'
    return ''


def html_search_products(shop_id, shop, query, soup, base, fuzzy_search, inaccuracy, *, candidate_filter=None):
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
            html_title_text(element, shop)
            for element in title_elements
            if element is not None
        )
        title = title.strip()
        if not title:
            continue
        if shop.tag_selector and 'дополнение' not in title.casefold():
            if any(tag.get_text(strip=True).casefold() == 'дополнение' for tag in card.select(shop.tag_selector)):
                title = 'Дополнение ' + title
        if shop.author_selector and (author := card.select_one(shop.author_selector)):
            name = author.get_text(" ", strip=True)
            if name and name.casefold() not in title.casefold():
                title += " — " + name
        url = shop_url(base, link.get("href", ""), product=True, drop_query=shop.drop_query)
        if not url or url in seen:
            continue
        if shop.reference_pattern and (reference := shop.reference_pattern.search(urlsplit(url).path)):
            code = reference[1].upper()
            if code not in title.upper():
                title += ' ' + code
        category = next((name for path, name in shop.path_categories if urlsplit(url).path.startswith(path)), '')
        if shop.category_type:
            selector, types = shop.category_type
            if label := card.select_one(selector):
                # Import only the type. The rest can name a compatible brand.
                section = label.get_text(' ', strip=True).casefold()
                category = next((kind for prefix, kind in types
                                 if section == prefix or section.startswith(prefix + ' ')), category)
        brand = shop.catalog_brand
        if brand:
            # A specialist retailer can also sell third-party goods.
            name = re.escape(brand)
            model = re.match(r'^([a-z]{1,6})\s*(\d+[a-z]*)\b', title, re.I)
            if not (re.search(rf'(?<![a-z0-9]){name}(?![a-z0-9])', urlsplit(url).path, re.I)
                    or (model and re.search(rf'(?<!для )\b{name} {model[1]}\s*{model[2]}\b',
                                            card.get_text(' ', strip=True), re.I))):
                brand = None
        if shop.brand_selector and (label := card.select_one(shop.brand_selector)):
            brand = label.get_text(' ', strip=True) or brand
            wanted = normalize_title(query)
            if brand and BRANDS.get(wanted) == wanted:
                # An abbreviation in the title may be a specification, not
                # the maker. Only apply this constraint to brand-only queries.
                maker = normalize_title(brand)
                if BRANDS.get(maker, maker) != wanted and wanted not in maker.split():
                    continue
        if not (candidate_filter or matches_search)(
                query, title, fuzzy_search, inaccuracy, category=category,
                extra=(brand.casefold(),) if brand else ()):
            continue
        facts = {'category': category} if category else {}
        if brand:
            facts['brand'] = brand
        if shop.invalid_price_label and shop.invalid_price_label in card.get_text(" ", strip=True).casefold():
            continue
        if shop.condition:
            facts['condition'] = shop.condition
        price = html_search_price(card, shop, facts)
        if price is None:
            continue
        status = listing_status(card)
        if status == 'unavailable':
            continue
        if status:
            facts['price_kind'] = status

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
            facts=facts or None,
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
