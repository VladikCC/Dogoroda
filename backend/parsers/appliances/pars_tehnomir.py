from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://www.tehnomir.by/module/iqitsearch/searchiqit', 's',
    'article.product-miniature', '.product-title a', '.product-price[content]',
    image='.product-thumbnail img',
)

parse_tehnomir = partial(parse_html_shop, "tehnomir", SEARCH)
