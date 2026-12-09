from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://7d.by/search', 'query',
    '.ms2_product', 'a[href]:not(.text-center)', '.ms2_form .price',
    image='.image img', split_cents=True,
)

parse_7d = partial(parse_html_shop, "7d", SEARCH)
