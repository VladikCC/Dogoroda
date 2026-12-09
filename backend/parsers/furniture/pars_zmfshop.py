from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://zmfshop.by/',
    query_param='s',
    cards='.product:has(.product-details-container)',
    title_link='.product-title a',
    prices=('.price ins .amount', '.price .amount'),
    params=(('post_type', 'product'),),
)

parse_zmfshop = partial(parse_html_shop, 'zmfshop', SEARCH)
