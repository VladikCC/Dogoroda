import requests

from ..core import HEADERS, HtmlSearch, html_fragment


BASE = "https://www.akshome.by/"
SEARCH = HtmlSearch(
    url=BASE,
    query_param="q",
    cards="a.title-search-result__item",
    title_link=":scope",
    title_text=".title-search-result__item-name",
    prices=".title-search-result__item-price-actual",
    image=".title-search-result__item-image",
    background_image=True,
)


def parse_akshome(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[akshome] Название товара не может быть пустым")
    response = requests.post(
        BASE, data={"q": query}, headers={**HEADERS, "X-Requested-With": "XMLHttpRequest"},
        timeout=10,
    )
    response.raise_for_status()
    return html_fragment("akshome", query, SEARCH, response.content, fuzzy_search, inaccuracy)
