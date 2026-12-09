from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url="https://aksamit.by/product/",
    query_param="q",
    cards=".catalog-section-item",
    title_link="a.catalog-section-item-name-link",
    prices=".catalog-section-item-price",
)

parse_aksamit = partial(parse_html_shop, "aksamit", SEARCH)
