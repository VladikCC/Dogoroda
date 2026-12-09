from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://ladybug.by/index.php', 'search',
    '.product-thumb', '.caption h4 a', 'meta[itemprop=price]',
    params=(('route', 'product/search'),),
)

parse_ladybug = partial(parse_html_shop, "ladybug", SEARCH)
