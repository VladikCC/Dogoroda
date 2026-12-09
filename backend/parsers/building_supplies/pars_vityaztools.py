from urllib.parse import quote

import requests

from ..core import HEADERS, HtmlSearch, html_fragment


SEARCH = HtmlSearch(
    url="https://vityaztools.by/search/",
    query_param="",
    cards=".ti-col",
    title_link=".ti-name a",
    prices=".ti-price-now",
    image=".ti-img img",
)


def parse_vityaztools(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[vityaztools] Название товара не может быть пустым")
    response = requests.get(SEARCH.url + quote(query, safe=""), headers=HEADERS, timeout=10)
    response.raise_for_status()
    return html_fragment("vityaztools", query, SEARCH, response.content, fuzzy_search, inaccuracy)
