from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://by-store.by/catalog/', 'q',
    '.catalog-block__inner', 'a.js-popup-title', 'span.price__new-val',
    params=(('type', 'catalog'),),
)

parse_bystore = partial(parse_html_shop, "bystore", SEARCH)
