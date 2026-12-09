from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://ram.by/catalogsearch', 'q',
    '.frame', '.title h3 a', '.price',
)

parse_ram = partial(parse_html_shop, "ram", SEARCH)
