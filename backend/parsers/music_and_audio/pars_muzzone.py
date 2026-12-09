from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://muzzone.by/catalog/', 'q',
    '.product-slide__inner', 'a.product-slide__title:has(.product-slide__name)',
    '.product-slide__price-cost',
    image='a.product-slide__title img',
)

parse_muzzone = partial(parse_html_shop, "muzzone", SEARCH)
