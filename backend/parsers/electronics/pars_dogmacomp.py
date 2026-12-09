from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://dogmacomp.by/search', 'q',
    '.catalog-products .catalog-item', 'a.catalog-item-name', ('.price-special', '.price-normal'),
)

parse_dogmacomp = partial(parse_html_shop, "dogmacomp", SEARCH)
