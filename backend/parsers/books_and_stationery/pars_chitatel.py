from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://chitatel.by/searchnew', 'query',
    '.w-product-item .frame', 'a.product-name__link', ('.w-price .price.new', '.w-price .price:not(.old)'),
    image='img.product-img',
)

parse_chitatel = partial(parse_html_shop, "chitatel", SEARCH)
