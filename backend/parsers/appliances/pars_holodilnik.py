from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://holodilnik.by/rezultaty-poiska', 'q',
    '#search-results article.product-small', 'a.product-small__link', '.product-price-box .price > span:first-child',
    title_text='.product-small__title',
    image='.product-small__image img',
)

parse_holodilnik = partial(parse_html_shop, "holodilnik", SEARCH)
