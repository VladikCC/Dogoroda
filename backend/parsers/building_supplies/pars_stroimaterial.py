from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://stroimaterial.by/poisk',
    query_param='query',
    cards='.product-card',
    title_link='.product-card__info a',
    prices='.product-card__prices',
)

parse_stroimaterial = partial(parse_html_shop, 'stroimaterial', SEARCH)
