from ..core import HtmlSearch, html_fragment
from ..offers import get_json


FOTERA_SEARCH = HtmlSearch(
    "https://fotera.by/template/find/extended", "findtext",
    ".ok-product", ".ok-product__title-cont a", ".ok-product__price-main",
    ignore_price=".ok-product__price-old",
)


def parse_fotera(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        return []
    fields = {"findtext": query, "charset": "utf-8", "page_num": "1", "sort": ""}
    files = {key: (None, value) for key, value in fields.items()}
    payload = get_json("POST", FOTERA_SEARCH.url, files=files)
    return html_fragment("fotera", query, FOTERA_SEARCH, payload["content"], fuzzy_search, inaccuracy)
