from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://redtool.by/', 'q',
    '.ut2-gl__body', 'a.product-title',
    '.ty-price',
    params=(('dispatch', 'products.search'), ('pname', 'Y'), ('search_performed', 'Y'), ('pcode_from_q', 'Y')),
)

parse_redtool = partial(parse_html_shop, "redtool", SEARCH)
