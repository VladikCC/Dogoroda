from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://server.by/index.php', 'search',
    '.ui-card-product', 'a.ui-card-product-title', ('.ui-card-product-sale', '.ui-card-product-normal'),
    params=(('route', 'product/search'),),
)

parse_server = partial(parse_html_shop, "server", SEARCH)
