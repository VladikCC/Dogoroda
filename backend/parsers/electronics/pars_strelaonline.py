from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://strelaonline.by/catalog/', 'q',
    '.inner_wrap', '.item-title a', '.price_matrix_wrapper .price_value',
)

parse_strelaonline = partial(parse_html_shop, "strelaonline", SEARCH)
