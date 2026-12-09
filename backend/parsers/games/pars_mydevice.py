from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://mydevice.by/search', 'filter_name',
    '.product-grid .item', '.name a', ('.price-new', '.price'),
    split_cents=True,
    cents_selector='.num_small',
)

parse_mydevice = partial(parse_html_shop, "mydevice", SEARCH)
