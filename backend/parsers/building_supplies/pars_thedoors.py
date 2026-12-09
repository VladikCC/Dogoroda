from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://thedoors.by/index.php',
    query_param='search',
    cards='.product-layout',
    title_link='.product-name a',
    prices=('.price-new', '.price .price_value'),
    params=(('route', 'product/search'),),
    image='.gallery-images img',
)

parse_thedoors = partial(parse_html_shop, 'thedoors', SEARCH)
