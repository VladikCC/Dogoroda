from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url="https://medoptica.by/search/",
    query_param="search",
    cards=".product-thumb:has(button.btn-general:not([disabled]))",
    title_link=".product-name a",
    prices=(".price .price-new", ".price"),
    ignore_price="del, s, .price-old",
    image=".image img",
    params=(("limit", "100"),),
    card_class="product-thumb",
)

parse_medoptica = partial(parse_html_shop, "medoptica", SEARCH)
