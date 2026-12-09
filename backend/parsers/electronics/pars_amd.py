from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://www.amd.by/search/', 'search',
    '.product-thumb', '.caption .title a', 'p.new-price',
    image='.sk-media img',
)

parse_amd = partial(parse_html_shop, "amd", SEARCH)
