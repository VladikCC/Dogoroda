from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://ultra.by/search/', 'q',
    'article.product-cat', '.product-cat-title a', '.product-cat-price-current',
)

parse_ultra = partial(parse_html_shop, "ultra", SEARCH)
