from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://uni.by/search/', 'q',
    '.item', 'a.title', '.price',
)

parse_uni = partial(parse_html_shop, "uni", SEARCH)
