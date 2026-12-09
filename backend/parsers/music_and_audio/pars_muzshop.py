from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://muzshop.by/search', 'searchText',
    '.res-search', 'a.review_author',
    '.paySearch .searchPrices',
    image='.search-photo',
    params=(('searchType', '6'), ('ModPagespeed', 'off')),
)

parse_muzshop = partial(parse_html_shop, "muzshop", SEARCH)
