from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://rulez.by/search/', 'q',
    '.catalog___item', 'a.product-title', '.product-new-price span',
)

parse_rulez = partial(parse_html_shop, "rulez", SEARCH)
