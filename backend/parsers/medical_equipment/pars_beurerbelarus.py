from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://beurer-belarus.by/catalog/', 'q',
    '.catalog-item-card', 'a.item-title', '.catalog-item-price',
    image='.item-image img', ignore_price='.unit, del, s', catalog_brand='Beurer',
)

parse_beurerbelarus = partial(parse_html_shop, "beurerbelarus", SEARCH)
