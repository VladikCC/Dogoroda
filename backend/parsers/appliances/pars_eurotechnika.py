from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://eurotechnika.by/catalog/', 'q',
    '.catalog_item', '.item-title a', '.price_matrix_wrapper .price_value',
)

parse_eurotechnika = partial(parse_html_shop, "eurotechnika", SEARCH)
