from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://multimart.by/search/', 'q',
    '.item.itm', 'a.item__title', '.price__new',
    image='.item__image',
)

parse_multimart = partial(parse_html_shop, "multimart", SEARCH)
