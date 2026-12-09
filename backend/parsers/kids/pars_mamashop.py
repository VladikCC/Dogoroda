from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://mamashop.by/catalog/',
    query_param='q',
    cards='.product-item',
    title_link='.product-item-title > a',
    prices='.product-item-price-current',
    image='a.product-item-image > img',
)

parse_mamashop = partial(parse_html_shop, "mamashop", SEARCH)
