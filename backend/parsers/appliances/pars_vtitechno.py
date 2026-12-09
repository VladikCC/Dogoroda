from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://vtitechno.by/index.php', 'search',
    '.product-layout .fm-module-item', '.fm-module-title a', '.fm-module-price-new',
    params=(('route', 'product/search'),),
    image='img.oct-lazy',
)

parse_vtitechno = partial(parse_html_shop, "vtitechno", SEARCH)
