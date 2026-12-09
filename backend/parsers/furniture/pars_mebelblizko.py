from ..core import HtmlSearch, html_fragment
from ..offers import get_json


SEARCH = HtmlSearch(
    url="https://mebelblizko.by/",
    query_param="q",
    cards=".ut2-gl__item",
    title_link="a.product-title",
    prices=".ty-price-num[id^='sec_discounted_price_']",
    image="img.ty-pict",
)


def parse_mebelblizko(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[mebelblizko] Название товара не может быть пустым")
    payload = get_json("GET", SEARCH.url, params={
        SEARCH.query_param: query,
        "dispatch": "products.search",
        "search_performed": "Y",
        "is_ajax": "1",
    })
    return html_fragment("mebelblizko", query, SEARCH, payload["text"], fuzzy_search, inaccuracy)
