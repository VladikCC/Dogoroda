from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://piano.by/search', 'word',
    '.card', 'a.card__title-overflow',
    '.card-row__price',
)

parse_piano = partial(parse_html_shop, "piano", SEARCH)
