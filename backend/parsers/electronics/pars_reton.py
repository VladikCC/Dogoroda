from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://reton.by/catalog/', 'q',
    '.static', 'a.name', '.price-container .price',
)

parse_reton = partial(parse_html_shop, "reton", SEARCH)
