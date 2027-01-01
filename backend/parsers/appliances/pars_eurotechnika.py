from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache, partial
import re
from time import monotonic

from bs4 import BeautifulSoup
import requests

from grouping.normalize import normalize_title
from grouping.search import terms
from ..core import HEADERS, HtmlSearch, parse_html_shop
from ..matching import matches_search

SEARCH = HtmlSearch(
    'https://eurotechnika.by/catalog/', 'q',
    '.catalog_item', '.item-title a', '.price_matrix_wrapper .price_value',
)

# Only read product properties absent from a priced, otherwise matching listing.
PROPERTIES = {
    'тип варочной поверхности': {'индукционная': 'индукционная', 'газовая': 'газовая'},
    'исполнение': {'встраиваемое': 'встраиваемая', 'встраиваемая': 'встраиваемая'},
}


@lru_cache(maxsize=256)
def properties(url, title, interval):
    if not re.fullmatch(r'https://eurotechnika\.by/catalog/\d+/', url):
        return None
    response = requests.get(url, headers=HEADERS, timeout=(2, 4), allow_redirects=False)
    if response.status_code != 200:
        return None
    soup = BeautifulSoup(response.content, 'lxml')
    if not soup.h1 or normalize_title(soup.h1.get_text(' ', strip=True)) != normalize_title(title):
        return None
    values = set()
    for row in soup.select('[itemprop=additionalProperty]'):
        key, value = row.select_one('[itemprop=name]'), row.select_one('[itemprop=value]')
        if key and value:
            choices = PROPERTIES.get(normalize_title(key.get_text(' ', strip=True)), {})
            if token := choices.get(normalize_title(value.get_text(' ', strip=True))):
                values.add(token)
    return sorted(values)


def refine(rows, query, fuzzy, inaccuracy):
    pending = [row for row in rows if not matches_search(query, row['title'], fuzzy, inaccuracy)]
    if not pending:
        return True
    deadline = monotonic() + 10

    def inspect(row):
        if monotonic() >= deadline:
            return False
        try:
            values = properties(row['product_url'], row['title'], int(monotonic() // 600))
        except requests.RequestException:
            return False
        if not values:
            return False
        title = row['title'] + ' — ' + ', '.join(values)
        if matches_search(query, title, fuzzy, inaccuracy):
            row['title'] = title
        return True

    # Limit fan-out across the entire search, including continuation pages.
    pending.sort(key=lambda row: bool((row['facts'] or {}).get('price_kind')))
    with ThreadPoolExecutor(max_workers=2) as pool:
        complete = all(list(pool.map(inspect, pending[:16])))
    rows[:] = [row for row in rows if matches_search(query, row['title'], fuzzy, inaccuracy)]
    return complete and len(pending) <= 16


def parse_eurotechnika(search_name, fuzzy_search=True, inaccuracy=10):
    wanted = set(terms(search_name))
    optional = wanted & {v for choices in PROPERTIES.values() for v in choices.values()}
    search = partial(parse_html_shop, 'eurotechnika', SEARCH, search_name, fuzzy_search, inaccuracy)
    if not fuzzy_search or not optional or not wanted & {'панель', 'поверхность', 'печь'}:
        return search()

    def candidate(query, title, fuzzy, limit, **context):
        return matches_search(query, title, fuzzy, limit, extra=optional)

    return search(candidate_filter=candidate, refine_products=refine)
