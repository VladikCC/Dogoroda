import json
import os
import socket
from contextlib import closing
from decimal import Decimal
from http.client import HTTPConnection
from urllib.parse import urlencode, urlsplit

from parsers.offers import Offer, parse_offer_feed


BASE = "https://www.wildberries.by"


class WildberriesConnection(HTTPConnection):
    def __init__(self, path):
        super().__init__("localhost", timeout=28)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.path)


def wildberries_page(query):
    path = os.environ.get("WILDBERRIES_BROWSER_SOCKET", "/run/wildberries-browser/browser.sock")
    with closing(WildberriesConnection(path)) as connection:
        connection.request("GET", "/search?" + urlencode({"query": query}))
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"[Wildberries] Браузерный сервис вернул HTTP {response.status}")
        return json.load(response)


def offer_price(row):
    sizes = row.get("sizes")
    if not isinstance(sizes, list):
        return None
    for size in sizes:
        price = size.get("price") if isinstance(size, dict) else None
        if not isinstance(price, dict):
            continue
        product = price.get("product")
        logistics = price.get("logistics", 0)
        if type(product) is int and product > 0 and type(logistics) is int and logistics >= 0:
            return Decimal(product + logistics).scaleb(-2)
    return None


def wildberries_offers(base, query):
    page = wildberries_page(query)
    if (
        not isinstance(page, dict) or page.get("currency") != "BYN"
        or not isinstance(page.get("products"), list) or not isinstance(page.get("images"), dict)
    ):
        raise ValueError("[Wildberries] Некорректная выдача в BYN")

    for row in page["products"]:
        if not isinstance(row, dict):
            continue
        article = row.get("id")
        title = row.get("name")
        if type(article) is not int or article <= 0 or not isinstance(title, str) or not title.strip():
            continue
        image = page["images"].get(str(article))
        if not isinstance(image, str) or not image:
            continue
        photo = urlsplit(image)
        if photo.scheme != "https" or not (photo.hostname or "").endswith(".wbbasket.ru"):
            continue
        price = offer_price(row)
        if price is not None:
            yield Offer(title, price, f"{base}/catalog/{article}/detail.aspx", image, article,
                        {"price_kind": "with_logistics", "variant_scope": "size"})


def parse_wildberries(search_name: str, fuzzy_search: bool = True, inaccuracy: int = 10):
    return parse_offer_feed("wildberries", BASE, wildberries_offers, search_name, fuzzy_search, inaccuracy)
