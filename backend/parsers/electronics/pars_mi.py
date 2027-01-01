from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://mi.by/search/', 'q',
    '.card-item', 'a.card-item__title', '.payment-info__price .current',
    ignore_price='.old, .payment-info__rate-price',
)

parse_mi = partial(parse_html_shop, "mi", SEARCH)
