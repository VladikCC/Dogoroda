from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://itmarket.by/catalog/', 'q',
    '.catalog-section-item', 'a.catalog-section-item-name-wrapper', '.catalog-section-item-price-discount-wrapper',
    image='.catalog-section-item-image-items img',
)

parse_itmarket = partial(parse_html_shop, "itmarket", SEARCH)
