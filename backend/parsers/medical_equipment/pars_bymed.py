from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://bymed.by/search',
    query_param='query',
    # The grid can close #products after its first cell. Keep the centre
    # column's siblings, but never include the unrelated specials sidebar.
    cards='#products .product-col, #column-center .centerBoxContentsFeatured .product-col',
    title_link='.prod-info a.name',
    prices=('.price .productSpecialPrice', '.price'),
)

parse_bymed = partial(parse_html_shop, 'bymed', SEARCH)
