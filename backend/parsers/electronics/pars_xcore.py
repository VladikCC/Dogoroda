from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://x-core.by/search/', 'q',
    '.xf-product-card', 'a[href]', 'span.xf-price__val',
    title_text='.xf-product-card__title',
)

parse_xcore = partial(parse_html_shop, "xcore", SEARCH)
