from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://www.rtk.by/catalog/', 'q',
    '.product-card-wrap', 'a.name', '.price-container > .price',
    image='a.img img[src]:not([src$="/no-photo.png"])',
)

parse_rtk = partial(parse_html_shop, "rtk", SEARCH)
