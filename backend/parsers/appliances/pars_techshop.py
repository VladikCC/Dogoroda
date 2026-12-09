from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://techshop.by/catalog/search/result', 'search',
    '.search_result .catalog-item', '.title a', '.prices .price:not(.old)',
    params=(('setsearchdata', '1'), ('category_id', '0'), ('search_type', 'all')),
    method='POST',
    image='img.jshop_img',
)

parse_techshop = partial(parse_html_shop, "techshop", SEARCH)
