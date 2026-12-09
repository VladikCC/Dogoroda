from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://globalsound.by/search/',
    query_param='q',
    cards='.good',
    title_link='a.good__name',
    prices='.good-prices__price',
)

parse_globalsound = partial(parse_html_shop, 'globalsound', SEARCH)
