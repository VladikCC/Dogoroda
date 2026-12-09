from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://laminado.by/search',
    query_param='search',
    cards='.search__item',
    title_link='.search__title',
    prices='.js-shop-price-num',
    image='.search__img',
)

parse_laminado = partial(parse_html_shop, "laminado", SEARCH)
