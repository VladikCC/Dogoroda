from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://santehall.by/catalog/', 'q',
    '.catalog_item_wrapp', '.item-title a', '.cost .price[data-currency="BYN"] .price_value',
    image='.image_wrapper_block img',
)

parse_santehall = partial(parse_html_shop, "santehall", SEARCH)
