import requests
from bs4 import BeautifulSoup, SoupStrainer

from ..core import HtmlSearch, save_html_search_results

SEARCH = HtmlSearch(
    "https://musicmarket.by/index.php", "q",
    ".ut2-gl__body", "a.product-title", ".ty-price",
    split_cents=True,
)


def parse_musicmarket(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[musicmarket] Название товара не может быть пустым")
    response = requests.get(SEARCH.url, params={
        "dispatch": "products.search",
        "pname": "Y",
        "search_performed": "Y",
        "q": query,
    }, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml", parse_only=SoupStrainer("div", class_="ut2-gl__body"))
    return save_html_search_results("musicmarket", SEARCH, query, soup, response.url, fuzzy_search, inaccuracy)
