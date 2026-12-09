from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://4play.by/catalog/', 'q',
    '.inner_wrap', '.item-title a', '.price_matrix_wrapper .price_value',
    params=(('type', 'catalog'),),
)

parse_4play = partial(parse_html_shop, "4play", SEARCH)
