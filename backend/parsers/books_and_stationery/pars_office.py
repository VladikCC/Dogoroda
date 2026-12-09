from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://office.by/catalog/', 'q',
    '.catalog_item', '.item-title a',
    '.price[data-currency="BYN"][data-value]:not(.discount)',
    price_attr='data-value',
)

parse_office = partial(parse_html_shop, "office", SEARCH)
