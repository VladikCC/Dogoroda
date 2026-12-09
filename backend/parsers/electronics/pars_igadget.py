from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://i-gadget.by/index.php', 'search',
    '.product-column__item', '.product-column__title a', ('.product-column__price .js-special', '.product-column__price .js-price:not(.del)'),
    params=(('route', 'product/search'),),
    price_attr='data-value',
)

parse_igadget = partial(parse_html_shop, "igadget", SEARCH)
