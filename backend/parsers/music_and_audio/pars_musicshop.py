from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://musicshop.by/catalog/', 'q',
    '.catalog-block__inner', 'a.js-popup-title', '.price__new-val meta[itemprop="price"]',
    image='.section-gallery-wrapper__item.active img',
)

parse_musicshop = partial(parse_html_shop, "musicshop", SEARCH)
