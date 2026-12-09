from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://beluvelirtorg.by/search/',
    query_param='q',
    cards='.mainCatalog__item',
    title_link='.mainCatalog__item-link',
    prices='.card-price__current',
)

parse_beluvelirtorg = partial(parse_html_shop, 'beluvelirtorg', SEARCH)
