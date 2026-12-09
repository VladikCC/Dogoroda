from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://www.mypc.by/catalog/', 'q',
    '.products-container .product-card', 'a.name', '.price-container .price',
    image='.img-product-link img',
)

parse_mypc = partial(parse_html_shop, "mypc", SEARCH)
