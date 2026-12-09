from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://veryby.by/search/',
    query_param='query',
    cards='.tov',
    title_link='.bumaga2 a',
    prices='.bumaga3 p',
    price_prefix='Цена:',
    image='.bumaga1 img',
)

parse_veryby = partial(parse_html_shop, 'veryby', SEARCH)
