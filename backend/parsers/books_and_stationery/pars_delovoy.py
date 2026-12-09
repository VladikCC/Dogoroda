from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://www.delovoy.by/search/', 'q',
    'tr.productItem', '.title_desktop a', '.prcs_price .price',
    image='.delovoyCatalogGallery img',
)

parse_delovoy = partial(parse_html_shop, "delovoy", SEARCH)
