from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://akro.by/catalog', 'search',
    '.product-wrapper', 'a.product-name', ('.product-special-price', '.product-normal-price'),
)

parse_akro = partial(parse_html_shop, "akro", SEARCH)
