from dataclasses import dataclass
from decimal import Decimal
from html import unescape
import json

from bs4 import BeautifulSoup, SoupStrainer
import requests

from database.db_config import save_products
from .core import HEADERS, normalize_byn_price, shop_url
from .matching import matches_search


@dataclass(frozen=True)
class Offer:
    title: str
    price: str | float | Decimal | None
    url: str
    image: str = ""
    product_id: str | int | None = None


def get_json(method, url, *, headers=None, **kwargs):
    response = requests.request(method, url, headers={**HEADERS, **(headers or {})}, timeout=10, **kwargs)
    response.raise_for_status()
    return json.loads(response.content)


def woo_offers(base, query, *, per_page=24, namespace="wc/store/v1", prefer_preview=False):
    rows = get_json("GET", f"{base}/wp-json/{namespace}/products", params={
        "search": query,
        "per_page": per_page,
        "_fields": "id,name,permalink,prices,images",
    })
    for row in rows:
        prices = row["prices"]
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
        yield Offer(row["name"], price, row["permalink"], src, row["id"])


def tecno_offers(base, query):
    for row in get_json("POST", base + "/search", data={"term": query}):
        if row.get("id") and row.get("productUrl") and row.get("price") is not None:
            yield Offer(row["title"], row["price"], row["productUrl"], row.get("thumbnailUrl") or "", row["id"])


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
        if not title or not matches_search(query, title, fuzzy_search, inaccuracy):
            continue
        price = normalize_byn_price(str(offer.price))
        url = shop_url(base, unescape(offer.url), product=True)
        if price is None or not url or url in seen:
            continue
        seen.add(url)
        products.append(dict(
            shop_product_id=str(offer.product_id or url),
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
    return save_offers(shop_id, base, query, load_offers(base, query), fuzzy_search, inaccuracy)
