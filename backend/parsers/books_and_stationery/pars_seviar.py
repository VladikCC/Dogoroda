import requests

from ..core import HEADERS, HtmlSearch, html_fragment

BASE = "https://seviar.by"
SEARCH = HtmlSearch(
    BASE + "/index.php?route=octemplates/module/oct_live_search", "key",
    ".rm-livesearch-list-item", ".rm-livesearch-list-item-name a",
    (".rm-price-new", ".rm-price:not(.rm-price-old)"),
)


def parse_seviar(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[seviar] Название товара не может быть пустым")
    response = requests.post(
        SEARCH.url, data={"key": query}, timeout=10,
        headers={**HEADERS, "Referer": BASE + "/", "X-Requested-With": "XMLHttpRequest"},
    )
    response.raise_for_status()
    return html_fragment("seviar", query, SEARCH, response.content, fuzzy_search, inaccuracy)
