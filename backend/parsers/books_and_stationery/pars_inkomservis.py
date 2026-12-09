from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://inkomservis.by/index.php',
    query_param='search',
    cards='.product-item',
    title_link='.title__price > a',
    prices=('.price-new', '.price'),
    params=(('route', 'product/search'),),
    image='img.img-default-image',
    ignore_price='span, s, del',
)

parse_inkomservis = partial(parse_html_shop, "inkomservis", SEARCH)
