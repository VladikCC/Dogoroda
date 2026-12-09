from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://prozakaz.by/search', 'term',
    '.product-card[data-product-id]', 'a.product-card-title', '.product-card-price',
    image='.product-card a img', ignore_price='span, del, s',
)

parse_prozakaz = partial(parse_html_shop, "prozakaz", SEARCH)
