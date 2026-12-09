from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://fotomagazin.by/search/', 'search',
    '.product-block-inner', '.caption .h4 a', ('.price-new', '.price'),
)

parse_fotomagazin = partial(parse_html_shop, "fotomagazin", SEARCH)
