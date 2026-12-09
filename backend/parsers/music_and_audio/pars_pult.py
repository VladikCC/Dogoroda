from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://pult.by/catalog/', 'q',
    '.inner_wrap', '.item-title a', ('.js_price_wrapper .price_matrix_wrapper .price_value', '.price_matrix_wrapper .price_value'),
)

parse_pult = partial(parse_html_shop, "pult", SEARCH)
