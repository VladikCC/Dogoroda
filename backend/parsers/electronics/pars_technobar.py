from functools import lru_cache, partial
import json
import re
import time

import requests
from bs4 import BeautifulSoup
from grouping.attributes import detect_kind
from grouping.normalize import COLORS, normalize_title

from ..core import HEADERS, normalize_byn_price
from ..offers import Offer, parse_offer_feed


TECHNOBAR_TRANSLITERATION = str.maketrans(dict(zip(
    "абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
    ("a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l", "m", "n",
     "o", "p", "r", "s", "t", "u", "f", "h", "ts", "ch", "sh", "sch", "", "y", "",
     "e", "yu", "ya"),
)))


TECHNOBAR_PRODUCT = re.compile(r'"product"\s*:\s*(?=\{)')


def search_rows(base, query):
    response = requests.get(
        base + "/search", params={"q": query},
        headers={**HEADERS, "Accept": "text/x-component", "RSC": "1"}, timeout=10,
    )
    response.raise_for_status()
    # The React Server Components stream carries the catalog card props as JSON.
    data = response.content.decode("utf-8")
    decoder = json.JSONDecoder()
    for match in TECHNOBAR_PRODUCT.finditer(data):
        row, _ = decoder.raw_decode(data, match.end())
        yield row


@lru_cache(maxsize=128)
def phone_details(url, title, interval):
    response = requests.get(url, headers=HEADERS, timeout=(2, 3), allow_redirects=False)
    if response.status_code != 200:
        return {}
    soup = BeautifulSoup(response.content, 'lxml')
    if not soup.h1 or normalize_title(soup.h1.get_text(' ', strip=True)) != normalize_title(title):
        return {}
    fields = {tr.th.get_text(strip=True): tr.td.get_text(' ', strip=True)
              for tr in soup.select('tr') if tr.th and tr.td}
    out = {}
    for label, key in [('Память', 'storage'), ('Оперативная память', 'ram')]:
        if match := re.fullmatch(r'([1-9]\d{0,3})(?:\s*(?:ГБ|GB))?', fields.get(label, ''), re.I):
            out[key] = match[1]
    if normalize_title(fields.get('Цвет', '')) in COLORS:
        out['color'] = fields['Цвет']
    return out


def technobar_offers(base, query):
    rows = list(search_rows(base, query))
    # The store indexes model names, but some capacities and finishes are
    # only in the product table. The original filter still sees the full query.
    phone = detect_kind(normalize_title(query)) == 'phone'
    if phone and not rows:
        parts = query.split()
        while parts and (normalize_title(parts[-1]) in COLORS or re.fullmatch(
                r'(?:(?:\d{1,2}/)?\d{2,4}(?:gb|гб)?|gb|гб)', parts[-1], re.I)):
            if parts[-1].isdigit() and int(parts[-1]) < 32:
                break
            parts.pop()
        model = ' '.join(parts)
        if model and model != query and re.search(r'\d', model):
            rows = list(search_rows(base, model))
    for row in rows:
        product_id = row.get("id")
        name = row.get("name")
        if (product_id is None or not name or not normalize_byn_price(str(row.get('totalPrice')))
                or row.get('availabilityStatus') == 'out_of_stock'):
            continue
        ascii_name = name.lower().translate(TECHNOBAR_TRANSLITERATION)
        slug = re.sub(r"[^a-z0-9]+", "-", ascii_name).strip("-")[:80].rstrip("-") or "tovar"
        url = f"/products/{product_id}-{slug}"
        facts = {}
        if row.get('availabilityStatus') == 'on_order':
            facts['price_kind'] = 'on_order'
        if (phone and len(rows) == 1 and str(product_id).isdigit()
                and detect_kind(normalize_title(name)) == 'phone'):
            try:
                attrs = phone_details(base + url, name, int(time.monotonic() // 300))
            except requests.RequestException:
                attrs = {}
            if attrs:
                facts['attributes'] = attrs
                if 'storage' in attrs and not re.search(r'\d\s*(?:[gt]b|[гт]б)\b', name, re.I):
                    ram = attrs['ram'] + '/' if 'ram' in attrs else ''
                    name += f" {ram}{attrs['storage']}GB"
                if 'color' in attrs and attrs['color'].casefold() not in name.casefold():
                    name += ' ' + attrs['color']
        yield Offer(name, row["totalPrice"], url, row.get("image") or "", product_id, facts or None)


parse_technobar = partial(parse_offer_feed, "technobar", "https://technobar.by", technobar_offers)
