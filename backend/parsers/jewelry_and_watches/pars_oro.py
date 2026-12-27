from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://oro.by/search/', 'search',
    '.product-grid', 'a.product-grid__link_name',
    ('.product-grid__price_special', '.product-grid__price:not(.product-grid__price_old)'),
    image="img.product-grid__img",
)

parse_oro = partial(parse_html_shop, "oro", SEARCH)
