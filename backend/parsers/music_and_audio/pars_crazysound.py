from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://crazysound.by/index.php',
    query_param='search',
    cards='.us-module-item',
    title_link='.us-module-title a',
    prices='.us-module-price-actual',
    params=(('route', 'product/search'),),
)

parse_crazysound = partial(parse_html_shop, 'crazysound', SEARCH)
