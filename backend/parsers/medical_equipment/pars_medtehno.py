from ..core import HtmlSearch, html_fragment
from ..offers import get_json


SEARCH = HtmlSearch(
    url="https://medtehno.by/index.php",
    query_param="text",
    cards="a.search-vars_item",
    title_link=":scope",
    title_text=".srch-product_name",
    prices=".srch-product_currentprc",
)


def parse_medtehno(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[medtehno] Название товара не может быть пустым")
    payload = get_json("GET", SEARCH.url, params={SEARCH.query_param: query, "route": "tool/moonshop/search"})
    return html_fragment("medtehno", query, SEARCH, payload.get("products") or "", fuzzy_search, inaccuracy)
