from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://www.miramax.by/catalog/', 'q',
    '.static', 'a.name', '.price',
)

parse_miramax = partial(parse_html_shop, "miramax", SEARCH)
