from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://gefest-shop.by/search', 'search',
    '.citem', '.itemdescr h1 a', 'span.price',
    method='POST',
    image='.bigimg img',
)

parse_gefestshop = partial(parse_html_shop, "gefestshop", SEARCH)
