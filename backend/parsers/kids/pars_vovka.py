from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://www.vovka.by/catalog/',
    query_param='q',
    cards='.catalog_item',
    title_link='.item-title a',
    prices='.price[data-value]',
    price_attr='data-value',
)

parse_vovka = partial(parse_html_shop, 'vovka', SEARCH)
