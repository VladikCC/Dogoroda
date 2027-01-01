from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://mersi.by/catalog/search/result', 'search',
    '.product_item', 'a.product_item_title',
    '.product_item_price',
    params=(('setsearchdata', '1'),),
    path_categories=tuple((f'/catalog/{section}/', 'Диван') for section in (
        'divany', 'uglovye-divany', 'modulnye-divany', 'malogabaritnye-divany', 'divany-dlya-kuhni',
    )) + (('/catalog/tahta/', 'Тахта'), ('/catalog/odnospalnye-krovati/', 'Кровать'),
          ('/catalog/dvukhspalnye-krovati/', 'Кровать')),
)

parse_mersi = partial(parse_html_shop, "mersi", SEARCH)
