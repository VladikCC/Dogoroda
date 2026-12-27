from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://texnomir.by/quick', 'search',
    '.card', 'a.btn-link', '.card-title',
    image='img:not([data-original$="/thumb/icon/"])',
)

parse_texnomir = partial(parse_html_shop, "texnomir", SEARCH)
