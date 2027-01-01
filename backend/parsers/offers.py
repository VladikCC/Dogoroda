from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
from html import unescape
import json
import re
import time

from bs4 import BeautifulSoup, SoupStrainer
import requests

from database.db_config import save_products
from grouping.search import terms
from .core import HEADERS, normalize_byn_price, price_facts, shop_url
from .facts import names, product_facts
from .matching import matches_search


class PartialOffers(list):
    incomplete = True


def load_details(urls, loader, *, limit):
    """Keep useful results but expose failed or deliberately skipped detail requests."""
    urls = list(urls)

    def fetch(url):
        try:
            return loader(url)
        except requests.RequestException:
            return False

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(fetch, urls[:limit]))
    partial = len(urls) > limit or any(row is False for row in results)
    rows = [row for row in results if row is not None and row is not False]
    return PartialOffers(rows) if partial else rows


@dataclass(frozen=True)
class Offer:
    title: str
    price: str | float | Decimal | None
    url: str
    image: str = ""
    product_id: str | int | None = None
    facts: dict | None = None


def get_json(method, url, *, headers=None, pagination=None, timeout=10, **kwargs):
    response = requests.request(method, url, headers={**HEADERS, **(headers or {})}, timeout=timeout, **kwargs)
    response.raise_for_status()
    if pagination is not None:
        pages = response.headers.get('X-WP-TotalPages', '')
        if pages.isdigit():
            pagination['pages'] = int(pages)
    return json.loads(response.content)


def woo_offers(base, query, *, per_page=48, namespace="wc/store/v1", prefer_preview=False):
    endpoint = f"{base}/wp-json/{namespace}/products"
    params = {
        "search": query,
        "per_page": per_page,
        "_fields": "id,name,permalink,prices,images,categories,brands,attributes,variations,is_in_stock,is_on_backorder",
    }
    offers, seen, pagination = [], set(), {}
    deadline = time.monotonic() + 18
    for page in range(1, 9):
        if page > 1:
            if time.monotonic() >= deadline:
                break
            time.sleep(.25)
        try:
            rows = get_json("GET", endpoint, params=params if page == 1 else {**params, "page": page},
                            pagination=pagination)
            if not isinstance(rows, list):
                raise ValueError("Invalid product page")
            fresh = [row for row in rows if isinstance(row, dict) and row.get("id") not in seen]
            if not fresh and page > 1:
                break
            seen.update(row.get("id") for row in fresh)
            offers.extend(woo_page(fresh, prefer_preview))
        except (requests.RequestException, ValueError, KeyError, TypeError):
            if page == 1:
                raise
            break
        if page >= pagination.get('pages', 1):
            return offers
    return PartialOffers(offers)


def woo_page(rows, prefer_preview):
    for row in rows:
        if row.get('is_in_stock') is False and not row.get('is_on_backorder'):
            continue
        if not row.get('id') or not row.get('name') or not row.get('permalink'):
            continue
        prices = row.get("prices") or {}
        amount = prices.get("price")
        if prices.get("currency_code") != "BYN" or not str(amount).isdigit():
            continue
        price = Decimal(amount).scaleb(-prices["currency_minor_unit"])
        image = next(iter(row.get("images") or []), {})
        src = image.get("src") or ""
        if prefer_preview:
            # Some shops publish full-size originals only for their own gallery.
            previews = (image.get("srcset") or "").split(",")
            src = next((entry.strip().split()[0] for entry in previews if entry.strip().endswith(" 600w")),
                       image.get("thumbnail") or src)
        brands = names(row.get("brands"))
        categories = names(row.get("categories"))
        # A sale is another taxonomy, not the type of the product.
        if game := next((c for c in categories if re.match(r'^игры (?:ps[345]|xbox|nintendo)\b', c, re.I)), None):
            categories = [c for c in categories if c != game] + [game]
        facts = product_facts(brand=brands[0] if len(brands) == 1 else None,
                              categories=categories,
                              variant_scope="multiple" if row.get("variations") else None,
                              price_kind="on_order" if row.get("is_on_backorder") else
                              "from" if prices.get("price_range") else None)
        yield Offer(row["name"], price, row["permalink"], src, row["id"], facts)


class LimitedOffers(PartialOffers):
    source_limit = 50


def search_refinements(query, rows):
    # The storefront has no page 2. Split broad searches by common product
    # types / brands from actual titles. Never expand a specific model number.
    if any(ch.isdigit() for ch in query):
        return []
    words = set(query.casefold().split())
    counts = Counter()
    for row in rows:
        title = (row.get("title") or "").casefold()
        if not all(word in title for word in words):
            continue
        tokens = re.findall(r"[^\W\d_]{3,}", title)
        token = next((t for t in tokens if t not in words and t not in ("для", "под", "без")), None)
        if token:
            counts[token] += 1
    return [f"{query} {token}" for token, count in counts.most_common(3) if count >= 2]


def tecno_offers(base, query):
    url = base + "/search"
    rows = get_json("POST", url, data={"term": query})
    limited = sum(bool(r.get("id") and r.get("productUrl") and r.get("price") is not None)
                  for r in rows) >= 50
    if limited and base in {"https://www.tecno.by", "https://texnomir.by",
                            "https://justmobile.by", "https://santehboom.by"}:
        def extra(term):
            try:
                data = get_json("POST", url, data={"term": term}, timeout=1.5)
                return data if isinstance(data, list) else []
            except (requests.RequestException, ValueError):
                return []

        with ThreadPoolExecutor(max_workers=3) as pool:
            batches = pool.map(extra, search_refinements(query, rows))
            rows = rows + [r for batch in batches for r in batch if isinstance(r, dict)]

    offers = []
    seen = set()
    for row in rows:
        product_id = row.get("id")
        if not product_id or product_id in seen or not row.get("productUrl") or row.get("price") is None:
            continue
        seen.add(product_id)
        # 0 = LimitedAvailability, 2 = OutOfStock. Prefer the original stock on overlap.
        status = row.get("stock")
        if status in (2, "2"):
            continue
        facts = {"price_kind": "on_order"} if status in (0, "0") else None
        offers.append(Offer(row.get("title"), row["price"], row["productUrl"],
                            row.get("thumbnailUrl") or "", product_id, facts))
    return LimitedOffers(offers) if limited else offers


def cms_search(base, query, settings):
    with requests.Session() as session:
        home = session.get(base, headers=HEADERS, timeout=10)
        home.raise_for_status()
        only_token = SoupStrainer("meta", attrs={"name": "csrf-token"})
        token = BeautifulSoup(home.content, "lxml", parse_only=only_token).find("meta")
        if token is None:
            raise ValueError(f"{base} не вернул данные формы поиска")
        response = session.post(base + "/SearchCms/ru/find-term", headers={
            **HEADERS, "Accept": "application/json", "X-CSRF-Token": token["content"],
        }, json={
            "name": query, "settings": settings, "searchType": "product", "structureId": None,
        }, timeout=10)
        response.raise_for_status()
        payload = response.json()

    items = (payload.get("data") or {}).get("items") or {}
    return items.get("product") or []


def cms_offers(base, query):
    for row in cms_search(base, query, {}):
        price = (row.get("offer") or {}).get("priceMain") or {}
        if (price.get("currentCalculateCurrency") or {}).get("name") != "BYN":
            continue
        image = row.get("image") or {}
        mini = (image.get("resizes") or {}).get("mini")
        src = mini or (image.get("data") or {}).get("url") or ""
        yield Offer(row["ProductLang"]["name"], price["calculateCurrencyPrice"], row["product"]["url"], src)


def save_offers(shop_id, base, query, offers, fuzzy_search, inaccuracy):
    products = []
    seen = set()
    for offer in offers:
        if not offer.title or not offer.url:
            continue
        title = unescape(offer.title).strip()
        context = offer.facts or {}
        brand = context.get("brand")
        if not title:
            continue
        maker = terms(brand) if isinstance(brand, str) else ()
        # A structured maker can identify a branded accessory even when
        # the shop has placed its name after a compatibility clause.
        asserted = (fuzzy_search and maker and terms(query) == maker
                    and re.search(r'\b(?:для|for)\b', title, re.I)
                    and not re.search(r'\b(?:копия|аналог|реплика|совместимый|ремонт|аренда|сертификат|демонстрация)\b', title, re.I))
        if not asserted and not matches_search(query, title, fuzzy_search, inaccuracy,
                                               category=context.get("category") or "", extra=maker):
            continue
        price = normalize_byn_price(str(offer.price))
        url = shop_url(base, unescape(offer.url), product=True)
        if price is None or not url or url in seen:
            continue
        seen.add(url)
        facts = {**(offer.facts or {}), **price_facts(str(offer.price))}
        products.append(dict(
            shop_product_id=str(offer.product_id or url),
            **({"facts": facts} if facts else {}),
            title=title,
            price=price,
            product_url=url,
            img_url=shop_url(base, unescape(offer.image)),
            shop_name=shop_id,
            currency="BYN",
        ))
    return save_products(products)


def parse_offer_feed(shop_id, base, load_offers, search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError(f"[{shop_id}] Название товара не может быть пустым")
    offers = load_offers(base, query)
    saved = save_offers(shop_id, base, query, offers, fuzzy_search, inaccuracy)
    if isinstance(offers, LimitedOffers):
        return LimitedOffers(saved)
    return PartialOffers(saved) if getattr(offers, 'incomplete', False) else saved
