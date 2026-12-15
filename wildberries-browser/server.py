import json
import logging
import os
import re
import socket
import subprocess
from contextlib import closing, contextmanager
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler
from itertools import count
from pathlib import Path
from socketserver import UnixStreamServer
from tempfile import TemporaryDirectory
from time import monotonic, sleep, time
from urllib.parse import parse_qs, urlencode, urlsplit

import requests
from websocket import create_connection


ORIGIN = "https://www.wildberries.by"
CATALOG_PATH = "/__internal/u-search/exactmatch/sng/common/v18/search"
CDN_MAP_URL = "https://cdn.wbbasket.ru/api/v3/upstreams"
BROWSER_SOCKET = Path(__file__).with_name("browser.sock")
TOKEN_REJECTED = {401, 403, 498}
CDN_HOST = re.compile(r"basket-\d+\.wbbasket\.ru")
MINSK_SEARCH = {
    "ab_testing": "false",
    "appType": 1,
    "curr": "byn",
    "dest": -59208,
    "hide_dtype": "11;13;15",
    "hide_ndflags": 294912,
    "hide_vflags": 4294967296,
    "inheritFilters": "false",
    "lang": "ru",
    "lat": 53.901328,
    "lon": 27.549044,
    "locale": "by",
    "resultset": "catalog",
    "sort": "popular",
    "spp": 30,
    "suppressSpellcheck": "false",
    "page": 1,
}


@contextmanager
def firefox(deadline):
    with TemporaryDirectory(prefix="dogoroda-wildberries-") as profile:
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
        with subprocess.Popen([
            os.environ.get("WILDBERRIES_FIREFOX_BINARY", "firefox"),
            "--headless", "--no-remote", "--profile", profile,
            "--remote-debugging-port", str(port), "about:blank",
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as process:
            try:
                while process.poll() is None and monotonic() < deadline:
                    try:
                        browser = create_connection(
                            f"ws://127.0.0.1:{port}/session", timeout=1, suppress_origin=True,
                        )
                    except ConnectionRefusedError:
                        sleep(0.1)
                    else:
                        with closing(browser):
                            yield browser
                        return
                raise RuntimeError("Firefox не запустил WebDriver BiDi")
            finally:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        process.kill()


class BrowserSession:
    def __init__(self, browser, deadline):
        self.browser = browser
        self.deadline = deadline
        self.command_ids = count(1)

    def receive(self):
        remaining = self.deadline - monotonic()
        if remaining <= 0:
            raise TimeoutError("Wildberries не загрузил выдачу вовремя")
        self.browser.settimeout(remaining)
        return json.loads(self.browser.recv())

    def command(self, method, **params):
        command_id = next(self.command_ids)
        self.browser.send(json.dumps({"id": command_id, "method": method, "params": params}))
        while True:
            message = self.receive()
            if message.get("id") == command_id:
                if message["type"] == "error":
                    raise RuntimeError(f"Firefox {method}: {message['message']}")
                return message["result"]


@dataclass(frozen=True)
class SearchSession:
    token: str = field(repr=False)
    user_agent: str
    expires_at: float


def open_search_session():
    deadline = monotonic() + 15
    host = urlsplit(ORIGIN).hostname
    with firefox(deadline) as browser:
        session = BrowserSession(browser, deadline)
        session.command("session.new", capabilities={})
        context = session.command("browsingContext.getTree")["contexts"][0]["context"]
        user_agent = session.command(
            "script.evaluate", expression="navigator.userAgent", target={"context": context}, awaitPromise=False,
        )["result"]["value"]
        session.command("browsingContext.navigate", context=context, url=ORIGIN + "/", wait="none")
        while monotonic() < deadline:
            cookies = session.command(
                "storage.getCookies", partition={"type": "context", "context": context},
                filter={"name": "x_wbaas_token"},
            )["cookies"]
            for cookie in cookies:
                scope = cookie["domain"].lstrip(".")
                value = cookie["value"]
                if (host == scope or host.endswith("." + scope)) and value["type"] == "string" and value["value"]:
                    return SearchSession(value["value"], user_agent, cookie.get("expiry", time() + 1800))
            sleep(0.2)
    raise TimeoutError("Wildberries не выдал cookie поисковой сессии")


def request_catalog(query, session):
    return requests.get(
        ORIGIN + CATALOG_PATH,
        params={**MINSK_SEARCH, "query": query},
        headers={
            "User-Agent": session.user_agent,
            "Accept": "application/json",
            "Referer": ORIGIN + "/catalog/0/search.aspx?" + urlencode({"search": query}),
        },
        cookies={"x_wbaas_token": session.token},
        timeout=5,
        allow_redirects=False,
    )


def get_image_routes():
    response = requests.get(CDN_MAP_URL, timeout=5)
    response.raise_for_status()
    routes = [
        (node["vol_range_from"], node["vol_range_to"], node["host"])
        for route in response.json()["origin"]["mediabasket_route_map"] if route["method"] == "range"
        for node in route["hosts"] if CDN_HOST.fullmatch(node["host"])
    ]
    if not routes:
        raise ValueError("Wildberries не вернул карту CDN фотографий")
    return routes


def image_url(article, revision, routes):
    volume = article // 100_000
    for lower, upper, host in routes:
        if lower <= volume <= upper:
            url = f"https://{host}/vol{volume}/part{article // 1000}/{article}/images/c516x688/1.webp"
            return f"{url}?picsUpdate={revision}" if type(revision) is int else url
    return None


class CatalogClient:
    def __init__(self):
        self.session = None
        self.routes = []
        self.routes_expire_at = 0

    def request(self, query):
        reused = self.session is not None and time() < self.session.expires_at
        if not reused:
            self.session = open_search_session()
        response = request_catalog(query, self.session)
        if response.status_code in TOKEN_REJECTED:
            self.session = None
            if reused:
                self.session = open_search_session()
                response = request_catalog(query, self.session)
                if response.status_code in TOKEN_REJECTED:
                    self.session = None
        if response.status_code != 200:
            raise RuntimeError(f"Wildberries не вернул каталог (HTTP {response.status_code})")
        return response.json()

    def fetch(self, query):
        payload = self.request(query)
        nested = payload.get("data")
        if payload.get("state") == 0 and isinstance(nested, dict) and nested.get("products") == []:
            # The API sometimes sends an empty state envelope in place of the catalog.
            sleep(0.2)
            payload = self.request(query)
        products = payload.get("products")
        # An unmatched search can return metadata before the site's recommendations.
        if "products" not in payload and isinstance(payload.get("search_result"), dict) and payload.get("query"):
            products = []
        if not isinstance(products, list):
            raise ValueError("Wildberries вернул некорректный список товаров")
        return {"currency": "BYN", "products": products, "images": self.images(products)}

    def images(self, products):
        photos = {
            row["id"]: row.get("picsUpdate") for row in products
            if isinstance(row, dict) and type(row.get("id")) is int and row["id"] > 0 and row.get("pics")
        }
        if not photos:
            return {}
        if monotonic() >= self.routes_expire_at:
            self.routes = get_image_routes()
            self.routes_expire_at = monotonic() + 3600
        images = {
            str(article): url for article, revision in photos.items()
            if (url := image_url(article, revision, self.routes)) is not None
        }
        if not images:
            self.routes_expire_at = 0
            raise ValueError("Карта CDN Wildberries не содержит адресов фотографий выдачи")
        return images


class SearchHandler(BaseHTTPRequestHandler):
    catalog = CatalogClient()

    def address_string(self):
        return "backend"

    def do_GET(self):
        path = urlsplit(self.path)
        query = parse_qs(path.query).get("query", [""])[0].strip()
        if path.path != "/search":
            self.send_error(404)
            return
        if not query:
            self.send_error(400)
            return

        try:
            body = json.dumps(self.catalog.fetch(query), ensure_ascii=False).encode()
        except Exception:
            logging.exception("Ошибка поиска Wildberries")
            self.send_error(502, "Wildberries search unavailable")
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    if BROWSER_SOCKET.is_socket():
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as existing:
            try:
                existing.connect(str(BROWSER_SOCKET))
            except ConnectionRefusedError:
                BROWSER_SOCKET.unlink()
            else:
                raise SystemExit("Сервис Wildberries уже запущен")
    os.umask(0o077)
    with UnixStreamServer(str(BROWSER_SOCKET), SearchHandler) as server:
        try:
            server.serve_forever()
        finally:
            BROWSER_SOCKET.unlink(missing_ok=True)
