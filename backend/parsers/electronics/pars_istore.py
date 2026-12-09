from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://i-store.by/catalog/', 'q',
    '.catalog-block__inner', 'a.js-popup-title', 'span.price__new-val',
)

parse_istore = partial(parse_html_shop, "istore", SEARCH)
