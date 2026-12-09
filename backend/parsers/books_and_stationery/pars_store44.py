from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url="https://store.4-4.by/search",
    query_param="text",
    cards=".product-teaser",
    title_link="a.product-title-link",
    prices=".product-price .field-price",
)

parse_store44 = partial(parse_html_shop, "store44", SEARCH)
