from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://bymed.by/search',
    query_param='query',
    cards='#products .product-col',
    title_link='.prod-info a.name',
    prices=('.price .productSpecialPrice', '.price'),
)

parse_bymed = partial(parse_html_shop, 'bymed', SEARCH)
