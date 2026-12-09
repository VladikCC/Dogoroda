from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://magazin-gefest.by/rezultaty-poiska', 'q',
    '#search-results article.product-small', 'a.product-small__link', '.product-price-box .price > span:first-child',
    image='.product-small__image img',
)

parse_magazingefest = partial(parse_html_shop, "magazingefest", SEARCH)
