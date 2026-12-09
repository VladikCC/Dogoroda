from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'http://www.e-brest.by/katalog/', 'ftext',
    'tr:has(a.op4)', ':scope > td > a.op4', ':scope > td > .cena',
    params=(('ftype', '0'),),
    method='POST',
    query_encoding='cp1251',
    image='.product-photo img',
)

parse_ebrest = partial(parse_html_shop, "ebrest", SEARCH)
