from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://masterdom.by/search/', 'q',
    '.catalog-block__inner', 'a.js-popup-title', 'span.price__new-val',
)

parse_masterdom = partial(parse_html_shop, "masterdom", SEARCH)
