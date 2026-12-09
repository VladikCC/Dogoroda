from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://netbox.by/index.php', 'search',
    '.product-grid', 'a.description-product__name', '.description-product__price-new',
    params=(('route', 'product/search'),),
    image='img.product-grid__img',
)

parse_netbox = partial(parse_html_shop, "netbox", SEARCH)
