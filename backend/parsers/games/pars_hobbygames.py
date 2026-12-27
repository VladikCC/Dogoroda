from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://hobbygames.by/catalog/search', 'keyword',
    '.product-card[data-product_id]', 'a.product-card-title, .product-card-title a', '.product-card-price__current',
    image='.product-card__image img',
)

parse_hobbygames = partial(parse_html_shop, "hobbygames", SEARCH)
