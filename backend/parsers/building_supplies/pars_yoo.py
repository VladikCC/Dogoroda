from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://yoo.by/index.php',
    query_param='search',
    cards='.product-thumb',
    title_link='h4 a',
    prices='.price [class^="price_no_format"]',
    params=(('route', 'product/search'),),
)

parse_yoo = partial(parse_html_shop, 'yoo', SEARCH)
