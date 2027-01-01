from functools import lru_cache, partial
import re
import time
from urllib.parse import urljoin

from bs4 import BeautifulSoup, SoupStrainer
import requests

from ..core import HEADERS, HtmlSearch, parse_html_shop
from ..matching import matches_search

SEARCH = HtmlSearch(
    'https://chitatel.by/searchnew', 'query',
    '.w-product-item .frame', 'a.product-name__link', ('.w-price .price.new', '.w-price .price:not(.old)'),
    image='img.product-img',
)


@lru_cache(maxsize=256)
def book_heading(url, interval):
    response = requests.get(url, headers=HEADERS, timeout=(2, 3), allow_redirects=False)
    if response.status_code != 200:
        return ''
    heading = BeautifulSoup(response.content, 'lxml', parse_only=SoupStrainer('h1')).h1
    return heading.get_text(' ', strip=True) if heading else ''


def complete_titles(soup, query, fuzzy_search, inaccuracy):
    # The catalog cuts off longer titles before the grade and keeps the author
    # and publication year in a separate element. Only fill missing headings.
    started = time.monotonic()
    count = 0
    for card in soup.select(SEARCH.cards):
        link = card.select_one(SEARCH.title_link)
        name = link.select_one('.name') if link else None
        if not name or not name.get_text(strip=True).endswith(('...', '…')):
            continue
        if matches_search(query, link.get_text(' ', strip=True), fuzzy_search, inaccuracy):
            continue
        url = urljoin(SEARCH.url, link.get('href', ''))
        if not re.fullmatch(r'https://chitatel\.by/catalog/book/\d+/?', url):
            continue
        if count >= 5 or time.monotonic() - started > 6:
            return False
        count += 1
        try:
            heading = book_heading(url, int(time.monotonic() // 300))
        except requests.RequestException:
            return False
        if not heading:
            return False
        prefix = name.get_text(strip=True).rstrip('.… ')
        if prefix and heading.casefold().startswith(prefix.casefold()):
            name.string = heading


parse_chitatel = partial(parse_html_shop, "chitatel", SEARCH, prepare_cards=complete_titles)
