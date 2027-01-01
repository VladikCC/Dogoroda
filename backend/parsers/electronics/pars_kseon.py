from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://kseon.by/catalog/', 'q',
    '.list_item_wrapp', '.item-title a', '.price_matrix_wrapper .price_value',
    brand_selector='a[href^="/info/brands/"]',
)

parse_kseon = partial(parse_html_shop, "kseon", SEARCH)
