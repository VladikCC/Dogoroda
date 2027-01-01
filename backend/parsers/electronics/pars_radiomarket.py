from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://radio-market.by/module/iqitsearch/searchiqit', 's',
    '.product-miniature', '.product-title a', '.product-price',
    category_type=('.product-category-name', (('пульты', 'Пульт'),)),
)

parse_radiomarket = partial(parse_html_shop, "radiomarket", SEARCH)
