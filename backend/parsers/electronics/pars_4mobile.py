from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://4mobile.by/search', 'q',
    '.catalog__list .catalog__item', 'a:has(p.title)', 'p.current',
    title_text='p.title',
)

parse_4mobile = partial(parse_html_shop, "4mobile", SEARCH)
