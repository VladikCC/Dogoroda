from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://officetonmarket.by/search/', 'q',
    '.p-card-tile', 'a.title-wrap__ttl',
    '.price-wrap__cur-val',
    image='img.prod-pic__image-main',
    catalog_redirect=True,
)

parse_officetonmarket = partial(parse_html_shop, "officetonmarket", SEARCH)
