from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://mobistock.by/index.php', 'search',
    '.product-thumb', '.name a', ('.price-new', 'p.price'),
    params=(('route', 'product/search'),),
)

parse_mobistock = partial(parse_html_shop, "mobistock", SEARCH)
