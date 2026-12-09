from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://vodopad.by/search/',
    query_param='q',
    cards='.tabloid',
    title_link='a.name',
    prices='a.price',
    ignore_price='del, s, .oldPrice, .old-price, .old',
)

parse_vodopad = partial(parse_html_shop, 'vodopad', SEARCH)
