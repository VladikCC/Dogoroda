from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://asus-shop.by/search', 'se',
    '.template-module-catalog-list-one', '.template-module-catalog-list-one-title a', '.template-module-catalog-list-one-price',
    ignore_price='.template-module-catalog-list-one-pricespec',
)

parse_asusshop = partial(parse_html_shop, "asusshop", SEARCH)
