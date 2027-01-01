"""Reproduce the storefront's inline markup. Store product fragments only."""
import gzip
import json
import sys
import time
from dataclasses import replace
from bs4 import BeautifulSoup
import requests

from corpus import RAW, write
from parsers.books_and_stationery.pars_delovoy import SEARCH
from parsers.core import html_search_products, HEADERS


def fetch(query):
    response = requests.get(SEARCH.url, params={'q': query}, headers=HEADERS, timeout=15)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, 'lxml')
    rows = []
    for card in soup.select(SEARCH.cards):
        a = card.select_one(SEARCH.title_link)
        if not a:
            continue
        assert a['href'].startswith('/catalog/') and 'TOVID=' in a['href']
        assert '&' not in a['href'] and not a.select('script,input')
        for tag in [a, *a.find_all(True)]:
            tag.attrs = {'href': a['href']} if tag is a else {}
        price = card.select_one(SEARCH.prices)
        rows.append([str(a), price.get_text(' ', strip=True) if price else ''])
    assert rows
    return rows


def main():
    result = []
    for q in ['ручка', 'бумага', 'папка', 'степлер', 'карандаш']:
        file = RAW / 'net' / f'delovoy-{q}.json.gz'
        if not file.exists():
            if '--fetch' not in sys.argv:
                raise FileNotFoundError(file)
            data = fetch(q)
            with gzip.open(file, 'wt') as f:
                json.dump(data, f, ensure_ascii=False)
            time.sleep(1)
        with gzip.open(file, 'rt') as f:
            data = json.load(f)
        soup = BeautifulSoup('<table>' + ''.join(
            f'<tr class="productItem"><td class="title_desktop">{title}</td>'
            f'<td class="prcs_price"><span class="price">{price}</span></td></tr>'
            for title, price in data) + '</table>', 'lxml')
        for fuzzy in (False, True):
            for tolerance in ([0, 10, 25] if fuzzy else [0]):
                counts = [len(html_search_products('delovoy', cfg, q, soup, SEARCH.url, fuzzy, tolerance))
                          for cfg in [replace(SEARCH, inline_title=False), SEARCH]]
                result.append((q, len(data), fuzzy, tolerance, *counts))
                print(result[-1], flush=True)
    write('highlights.csv', 'query cards fuzzy inaccuracy before after', result)


if __name__ == '__main__':
    main()
