from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://24shop.by/search/', 'q',
    '.catalog_table__item', 'a.pseudo-link[title]', '.catalog-byn-prices .price',
    title_attr='title',
    split_cents=True,
)

parse_24shop = partial(parse_html_shop, "24shop", SEARCH)
