from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://310.by/search/', 'search',
    '.main-products .product-layout', 'a.product-img', ('.price-new', '.price-normal'),
    title_text='img.img-first',
    title_attr='alt',
    image='img.img-first',
)

parse_310 = partial(parse_html_shop, "310", SEARCH)
