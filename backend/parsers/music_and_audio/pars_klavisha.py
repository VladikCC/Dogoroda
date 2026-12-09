from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://klavisha.by/search',
    query_param='q',
    cards='.product-cat',
    title_link='.product-cat-title > a',
    prices='.product-cat-price-current',
    image='.product-cat-image',
)

parse_klavisha = partial(parse_html_shop, "klavisha", SEARCH)
