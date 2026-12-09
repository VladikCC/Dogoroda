from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://mersi.by/catalog/search/result', 'search',
    '.product_item', 'a.product_item_title',
    '.product_item_price',
    params=(('setsearchdata', '1'),),
)

parse_mersi = partial(parse_html_shop, "mersi", SEARCH)
