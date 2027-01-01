from functools import partial

from ..core import HtmlSearch
from ..paged import parse_paged_shop


SEARCH = HtmlSearch(
    url='https://mamashop.by/catalog/',
    query_param='q',
    cards='.product-item',
    title_link='.product-item-title > a',
    prices='.product-item-price-current',
    image='a.product-item-image > img',
    card_class="product-item",
)

parse_mamashop = partial(parse_paged_shop, "mamashop", SEARCH)
