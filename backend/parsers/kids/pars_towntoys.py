from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://towntoys.by/index.php',
    query_param='search',
    cards='.product-thumb',
    title_link='.caption a[href]',
    prices=('.price-new', '.price'),
    params=(('route', 'product/search'),),
)

parse_towntoys = partial(parse_html_shop, 'towntoys', SEARCH)
