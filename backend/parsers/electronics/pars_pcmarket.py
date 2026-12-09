from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://pcmarket.by/products', 'keyword',
    '.goodTile', '.name a', '.priceBlock [itemprop=price]',
)

parse_pcmarket = partial(parse_html_shop, "pcmarket", SEARCH)
