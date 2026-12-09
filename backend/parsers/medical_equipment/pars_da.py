from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://da.by/catalog/',
    query_param='q',
    cards='.catalog_item_wrapp',
    title_link='.item-title a.dark_link',
    prices='.price:not(.discount) .price_value',
)

parse_da = partial(parse_html_shop, 'da', SEARCH)
