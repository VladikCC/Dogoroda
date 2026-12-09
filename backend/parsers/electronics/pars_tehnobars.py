from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://tehnobars.by/search/', 'q',
    '.items .item.product', 'a.name', 'a.price',
    params=(('r', 'Y'),),
)

parse_tehnobars = partial(parse_html_shop, "tehnobars", SEARCH)
