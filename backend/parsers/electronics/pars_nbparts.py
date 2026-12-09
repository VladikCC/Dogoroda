from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://nbparts.by/katalog/', 'q',
    '.catalog_item', '.item-title a', '.price_matrix_wrapper .price_value',
)

parse_nbparts = partial(parse_html_shop, "nbparts", SEARCH)
