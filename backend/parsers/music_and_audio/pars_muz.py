from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://muz.by/catalog/search.php', 'q',
    '.catalog-item', 'a.catalog-item__name',
    '.catalog-item__price',
)

parse_muz = partial(parse_html_shop, "muz", SEARCH)
