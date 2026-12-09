from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://sound.by/catalog/',
    query_param='q',
    cards='.catalog_item',
    title_link='a.js-notice-block__title',
    prices='.price[data-currency="BYN"][data-value]',
    price_attr='data-value',
    card_class="catalog_item",
)

parse_sound = partial(parse_html_shop, 'sound', SEARCH)
