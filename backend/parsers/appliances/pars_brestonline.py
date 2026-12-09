import requests

from ..core import HEADERS, HtmlSearch, html_fragment


BRESTONLINE_SEARCH = HtmlSearch(
    "https://b-on.by/search/query", "query",
    ".product-card", "a.product-card__name", ".product-card__price",
    image=".product-card__image img",
)


def parse_brestonline(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        return []
    response = requests.post(
        BRESTONLINE_SEARCH.url, json={"query": query},
        headers={**HEADERS, "Accept": "application/json", "X-Requested-With": "fetch"},
        timeout=10,
    )
    response.raise_for_status()
    content = "".join(card["html"] for card in response.json()["cards"])
    return html_fragment("brestonline", query, BRESTONLINE_SEARCH, content, fuzzy_search, inaccuracy)
