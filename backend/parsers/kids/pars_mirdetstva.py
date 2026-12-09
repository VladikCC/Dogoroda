from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://mirdetstva.by/search', 'search',
    '.product-block-inner', '.caption h4 a', ('.price .price-new', '.price'),
    image='.image img', ignore_price='.price-old, del, s',
)

parse_mirdetstva = partial(parse_html_shop, "mirdetstva", SEARCH)
