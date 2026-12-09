from ..core import HtmlSearch, html_fragment
from ..offers import get_json


DIGITALHOUSE_SEARCH = HtmlSearch(
    "https://digitalhouse.by/search/q/q", "q",
    "li.search-result", ".search-result__content a", ".price-group .price-badge",
    image=".search-result__image img",
)


def parse_digitalhouse(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        return []
    payload = get_json("GET", DIGITALHOUSE_SEARCH.url, params={"q": query})
    return html_fragment("digitalhouse", query, DIGITALHOUSE_SEARCH, payload["data"], fuzzy_search, inaccuracy)
