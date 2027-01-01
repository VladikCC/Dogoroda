from functools import partial

from ..core import HtmlSearch
from ..paged import parse_paged_shop

SEARCH = HtmlSearch(
    'https://i-store.by/catalog/', 'q',
    '.catalog-block__inner', 'a.js-popup-title', 'span.price__new-val',
    params=(("ajax_get", "Y"),), card_class="catalog-block__inner",
)

parse_istore = partial(parse_paged_shop, "istore", SEARCH)
