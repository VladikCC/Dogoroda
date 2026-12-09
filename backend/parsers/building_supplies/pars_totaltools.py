from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://total-tools.by/search/', 'search',
    '.product-item', 'a.product-item__heading', '.product-item__price .price-main',
    image='.image-link img',
)

parse_totaltools = partial(parse_html_shop, "totaltools", SEARCH)
