from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://matras.by/search/', 'search',
    '.catalogue__products-list-item', 'a.products-list__name', '.catalogue__price',
    image='.products-list__img > img[src], img.js-img-hover[src]:not([src^="data:"])',
)

parse_matras = partial(parse_html_shop, "matras", SEARCH)
