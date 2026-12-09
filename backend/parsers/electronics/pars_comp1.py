from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://comp1.by/search/', 'search',
    '#content .product-thumb', '.caption h3 a', '.price',
)

parse_comp1 = partial(parse_html_shop, "comp1", SEARCH)
