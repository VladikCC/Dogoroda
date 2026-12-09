from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://officemag.by/magazin/search', 'search_text',
    '.shop2-product-item', '.product-name a',
    '.price-current',
)

parse_officemag = partial(parse_html_shop, "officemag", SEARCH)
