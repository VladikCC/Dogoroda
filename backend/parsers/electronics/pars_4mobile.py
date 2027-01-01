from functools import partial

from ..core import HtmlSearch
from ..paged import parse_paged_shop

SEARCH = HtmlSearch(
    'https://4mobile.by/search', 'q',
    '.catalog__list .catalog__item', 'a:has(p.title)', 'p.current',
    title_text='p.title',
    card_class="catalog__list",
)

parse_4mobile = partial(parse_paged_shop, "4mobile", SEARCH)
