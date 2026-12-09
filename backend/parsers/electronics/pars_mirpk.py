from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'http://mirpk.by/index.php', 'search',
    '#content .product-thumb', '.caption h4 a', 'p.price',
    params=(('route', 'product/search'),),
    title_text='img.center-add_img',
    title_attr='alt',
)

parse_mirpk = partial(parse_html_shop, "mirpk", SEARCH)
