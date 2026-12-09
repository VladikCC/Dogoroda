from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://mmg.by/search', 'q',
    '.product-table-row', '.product-name a', '.price-current',
)

parse_mmg = partial(parse_html_shop, "mmg", SEARCH)
