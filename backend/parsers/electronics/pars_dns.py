from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://dns-shop.by/ru/search/', 'q',
    '.catalog-category-product', 'a.catalog-category-product__image-url', '.catalog-product-purchase__current-price',
    title_text='.catalog-category-product__image-url img',
    title_attr='alt',
)

parse_dns = partial(parse_html_shop, "dns", SEARCH)
