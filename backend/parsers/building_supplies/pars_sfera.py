import requests

from ..core import HEADERS, HtmlSearch, html_fragment

BASE = "https://sfera.by"
SEARCH = HtmlSearch(
    BASE + "/index.php?route=octemplates/module/oct_live_search", "key",
    ".us-livesearch-list-item", ".us-livesearch-list-item-name a", ".us-price-actual",
)


def parse_sfera(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[sfera] Название товара не может быть пустым")
    response = requests.post(
        SEARCH.url, data={"key": query}, timeout=10,
        headers={**HEADERS, "Referer": BASE + "/", "X-Requested-With": "XMLHttpRequest"},
    )
    response.raise_for_status()
    return html_fragment("sfera", query, SEARCH, response.content, fuzzy_search, inaccuracy)
