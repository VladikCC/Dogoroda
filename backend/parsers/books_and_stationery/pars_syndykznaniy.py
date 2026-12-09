from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://syndykznaniy.by/index.php',
    query_param='search',
    cards='.product-thumb',
    title_link='a.product-thumb__name',
    prices='.product-thumb__price',
    params=(('route', 'product/search'),),
)

parse_syndykznaniy = partial(parse_html_shop, 'syndykznaniy', SEARCH)
