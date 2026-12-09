from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://technix.by/search/', 'search',
    '#content .product-thumb', '.caption h4 a', ('.price-new', 'p.price'),
)

parse_technix = partial(parse_html_shop, "technix", SEARCH)
