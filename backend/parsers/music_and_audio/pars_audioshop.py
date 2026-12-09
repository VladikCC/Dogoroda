from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url="https://audioshop.by/search/",
    query_param="search",
    cards=".product-thumb",
    title_link=".caption h4 a",
    prices=(".price .price-new", ".price"),
    ignore_price="del, s, .price-old",
)

parse_audioshop = partial(parse_html_shop, "audioshop", SEARCH)
