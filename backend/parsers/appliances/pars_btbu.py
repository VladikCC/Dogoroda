from functools import partial

from grouping.conditions import CATALOG_CONDITION

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://btbu.by/search/', 'search',
    '.fm-module-item', '.fm-module-title a', '.fm-module-price-new',
    condition=CATALOG_CONDITION['btbu'],
)

parse_btbu = partial(parse_html_shop, "btbu", SEARCH)
