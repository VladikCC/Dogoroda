from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://224.by/catalog/', 'q',
    'article.pc', 'a.nm', '.pr b',
    image='.pimg',
)

parse_224 = partial(parse_html_shop, "224", SEARCH)
