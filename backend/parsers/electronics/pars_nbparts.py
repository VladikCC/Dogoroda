from functools import partial

from ..core import HtmlSearch
from ..paged import parse_paged_shop

SEARCH = HtmlSearch(
    'https://nbparts.by/katalog/', 'q',
    '.catalog_item', '.item-title a', '.price_matrix_wrapper .price_value',
    path_categories=(('/katalog/komplektuyushhie-dlya-planshetov-navigatorov/tachskrin-dlya-plansheta/',
                      'Тачскрин для планшета'),),
    params=(("ajax_get", "Y"),), card_class="catalog_item",
)

parse_nbparts = partial(parse_paged_shop, "nbparts", SEARCH)
