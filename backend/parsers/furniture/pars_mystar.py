from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://mystar.by/search/index.php', 'q',
    '.catalog-card', '.catalog-card__title a',
    '.catalog-card__new-price',
    image='img.catalog-card__img',
)

parse_mystar = partial(parse_html_shop, "mystar", SEARCH)
