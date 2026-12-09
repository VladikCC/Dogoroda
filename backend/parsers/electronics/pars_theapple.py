from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://theapple.by/search/', 'search',
    '.product-card__inner', '.product-card__title a', ('.price-new', '.product-card__price'),
)

parse_theapple = partial(parse_html_shop, "theapple", SEARCH)
