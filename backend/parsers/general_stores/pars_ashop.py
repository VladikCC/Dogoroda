from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://a-shop.by/search', 'q',
    'ol.search-result li.search-teaser-catitem', '.caption > a', 'input[name=price]',
    price_attr='value',
)

parse_ashop = partial(parse_html_shop, "ashop", SEARCH)
