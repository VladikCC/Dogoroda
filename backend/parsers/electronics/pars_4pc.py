from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://www.4pc.by/computers/index.html', 'f[textsearch]',
    '.row:has(> .col-md-7):has(a.catalog-name)', 'a.catalog-name', '.price',
)

parse_4pc = partial(parse_html_shop, "4pc", SEARCH)
