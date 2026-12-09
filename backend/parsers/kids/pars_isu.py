from ..core import HtmlSearch, html_fragment
from ..offers import get_json


SEARCH = HtmlSearch(
    url="https://www.isu.by/search/",
    query_param="s",
    cards=".row:has(> .col-lg-10)",
    title_link=".col-lg-10 > div > a[href]",
    prices=".col-lg-10 > div > span",
)


def parse_isu(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[isu] Название товара не может быть пустым")
    payload = get_json("POST", SEARCH.url, data={SEARCH.query_param: query, "type": "search"})
    return html_fragment("isu", query, SEARCH, payload.get("content") or "", fuzzy_search, inaccuracy)
