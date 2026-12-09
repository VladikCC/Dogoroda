from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://gtx.by/catalog/', 'q',
    '.product-card-wrap', 'a.name', '.price-container > .price',
    image='a.img-product-link img[src]:not([src$="/no-photo.png"])',
)

parse_gtx = partial(parse_html_shop, "gtx", SEARCH)
