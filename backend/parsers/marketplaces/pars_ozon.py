import json
import os
import re
import socket
from http.client import HTTPConnection
from urllib.parse import urlencode, urlsplit

import requests

from parsers.core import HEADERS, normalize_byn_price, price_facts, shop_url
from parsers.offers import Offer, parse_offer_feed


BASE = "https://ozon.by"
COMPOSER_PATH = "/api/composer-api.bx/page/json/v2"


def object_data(value):
    return value if isinstance(value, dict) else {}


def objects(value):
    if isinstance(value, list):
        yield from (entry for entry in value if isinstance(entry, dict))


def tile_offer(tile, base):
    link = object_data(tile.get("action")).get("link")
    if not isinstance(link, str):
        return None
    url = shop_url(base, link, product=True, drop_query=True)
    if not url:
        return None
    parts = urlsplit(url)
    if parts.hostname not in {"ozon.by", "www.ozon.by"} or not parts.path.startswith("/product/"):
        return None

    title = ""
    price = None
    facts = None
    for atom in objects(tile.get("mainState")):
        text = object_data(atom.get("textDS"))
        test_info = object_data(text.get("testInfo"))
        if atom.get("id") == "name" or test_info.get("automatizationId") == "tile-name":
            title = text.get("text") or object_data(atom.get("textAtom")).get("text") or title

        for value in objects(object_data(atom.get("priceV2")).get("price")):
            raw_price = value.get("text")
            if (
                price is None and value.get("textStyle") == "PRICE"
                and isinstance(raw_price, str) and re.search(r"(?:BYN|Br)\s*$", raw_price, re.I)
            ):
                price = normalize_byn_price(raw_price)
                facts = price_facts(raw_price) or None

    if not isinstance(title, str) or not title.strip() or price is None:
        return None

    for item in objects(object_data(tile.get("tileImage")).get("items")):
        link = object_data(item.get("image")).get("link")
        if isinstance(link, str) and (image := shop_url(base, link)):
            return Offer(title, price, base + parts.path, image, tile.get("sku") or tile.get("id"), facts)
    return None


class BrowserConnection(HTTPConnection):
    def __init__(self, path):
        super().__init__("localhost", timeout=30)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.path)


def composer_page(base, query):
    browser_socket = os.environ.get("OZON_BROWSER_SOCKET")
    if browser_socket:
        connection = BrowserConnection(browser_socket)
        try:
            connection.request("GET", "/search?" + urlencode({"query": query}))
            response = connection.getresponse()
            if response.status != 200:
                raise RuntimeError(f"[Ozon] Браузерный сервис вернул HTTP {response.status}")
            return json.load(response)
        finally:
            connection.close()

    search_path = "/search/?" + urlencode({"text": query})
    with requests.Session() as session:
        session.max_redirects = 2
        response = session.get(
            base + COMPOSER_PATH,
            params={"url": search_path},
            headers={**HEADERS, "Accept": "application/json", "x-o3-app-name": "dweb_client"},
            timeout=10,
        )
    response.raise_for_status()
    if response.status_code != 200:
        raise RuntimeError(f"[Ozon] Composer API вернул HTTP {response.status_code}")
    return response.json()


def composer_offers(base, query):
    widgets = object_data(composer_page(base, query)).get("widgetStates")
    if not isinstance(widgets, dict):
        raise ValueError("[Ozon] В ответе Composer API отсутствует widgetStates")

    for name, widget in widgets.items():
        if not name.startswith("tileGrid"):
            continue
        if isinstance(widget, str):
            try:
                widget = json.loads(widget)
            except json.JSONDecodeError:
                continue
        for tile in objects(object_data(widget).get("items")):
            offer = tile_offer(tile, base)
            if offer:
                yield offer


def parse_ozon(search_name: str, fuzzy_search: bool = True, inaccuracy: int = 10):
    return parse_offer_feed("ozon", BASE, composer_offers, search_name, fuzzy_search, inaccuracy)
