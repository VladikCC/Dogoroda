import re
import time
from functools import partial

import requests
from bs4 import BeautifulSoup, SoupStrainer

from grouping.normalize import normalize_title
from ..core import HEADERS, HtmlSearch, parse_html_shop
from ..matching import matches_search

SEARCH = HtmlSearch(
    'https://musicshop.by/catalog/', 'q',
    '.catalog-block__inner', 'a.js-popup-title', '.price__new-val meta[itemprop="price"]',
    image='.section-gallery-wrapper__item.active img',
)


INSTRUMENT = re.compile(
    r"\b(?:пианино|рояль|фортепиано|синтезатор|(?:электро|бас-)?гитара|саксофон|"
    r"скрипка|флейта|микрофон|наушники|усилитель|микшер|звуковая карта|ударная установка)\b", re.I)


def detail_role(row):
    url = row["product_url"]
    if not url.startswith("https://musicshop.by/catalog/"):
        return "unverified"
    response = requests.get(url, headers=HEADERS, timeout=(1, 2), allow_redirects=False)
    response.raise_for_status()
    if response.status_code != 200:
        return "unverified"
    soup = BeautifulSoup(response.content, "lxml", parse_only=SoupStrainer(["h1", "meta"]))
    description = soup.select_one('meta[itemprop="description"]')
    if not soup.h1 or normalize_title(soup.h1.get_text(" ", strip=True)) != normalize_title(row["title"]):
        return "unverified"
    text = description.get("content", "").strip() if description else ""
    if not text:
        return "unverified"
    if re.match(r"стойка\b", text, re.I):
        row["title"] = re.sub(r"^(?:цифровое )?пианино\s+", "Стойка ", row["title"], flags=re.I)
        return "accessory"
    if re.match(r"(?:комплектующие|винт|запчасть)\b", text, re.I):
        return "part"
    if re.match(r"(?:защитный )?(?:чехол|адаптер|блок питания|кабель|ремень)\b", text, re.I):
        return "accessory"
    # A description of a fitting can mention its target in a later line.
    if INSTRUMENT.search(text.splitlines()[0]) and not re.search(r"\bдля\b", text.splitlines()[0], re.I):
        return None
    return "unverified"


def verify_listings(rows, query, fuzzy_search, inaccuracy):
    # Some accessory listings inherit the instrument's title. Share one
    # lookup budget across all pages, including when a store times out.
    if not (re.fullmatch("[a-zA-Z]+", query) or re.search(r"\bпианино\b", query, re.I)
            or any(re.match(r"^(?:цифровое )?пианино\b", r["title"], re.I) for r in rows)):
        return True
    deadline = time.monotonic() + 4
    complete = True
    # Spend the shared budget on plausible instruments first, preserving
    # store order in the response.
    candidates = sorted(rows, key=lambda r: (not INSTRUMENT.search(r["title"]), float(r["price"])))
    for index, row in enumerate(candidates):
        role = "unverified"
        if index < 5 and time.monotonic() < deadline:
            try:
                role = detail_role(row)
            except requests.RequestException:
                deadline = 0
        if role:
            row["facts"] = {**(row.get("facts") or {}), "catalog_role": role}
        if role == "unverified":
            complete = False
    rows[:] = [row for row in rows if matches_search(query, row["title"], fuzzy_search, inaccuracy)]
    return complete


parse_musicshop = partial(parse_html_shop, "musicshop", SEARCH, refine_products=verify_listings)
