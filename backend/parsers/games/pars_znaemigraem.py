from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://znaemigraem.by/catalog/',
    query_param='q',
    cards='.catalog-item',
    title_link='a.name',
    prices='.catalog-item__price',
)

parse_znaemigraem = partial(parse_html_shop, 'znaemigraem', SEARCH)
