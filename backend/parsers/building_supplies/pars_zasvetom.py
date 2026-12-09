from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://zasvetom.by/catalog/',
    query_param='q',
    cards='.catalog_item',
    title_link='a.js-notice-block__title',
    prices='.price[data-currency="BYN"] .price_value',
    card_class="catalog_item",
)

parse_zasvetom = partial(parse_html_shop, 'zasvetom', SEARCH)
