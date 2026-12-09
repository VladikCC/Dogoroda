from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://igromaster.by/catalog/',
    query_param='q',
    cards='.product-item',
    title_link='.product-item-title > a',
    prices='.product-item-price-current',
    image='a.product-item-image > img',
)

parse_igromaster = partial(parse_html_shop, "igromaster", SEARCH)
