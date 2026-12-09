from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://fotomix.by/search/', 'search',
    '.products-container .card', '.card-title a', '.price .h6',
    ignore_price='s',
)

parse_fotomix = partial(parse_html_shop, "fotomix", SEARCH)
