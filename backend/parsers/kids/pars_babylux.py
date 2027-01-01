from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://babylux.by/index.php',
    query_param='search',
    cards='.catalog__item',
    title_link='.catalog__item-title a',
    prices='.catalog__item-price',
    ignore_price='del, s, .catalog__item-price > span',
    params=(('route', 'product/search'),),
)

parse_babylux = partial(parse_html_shop, 'babylux', SEARCH)
