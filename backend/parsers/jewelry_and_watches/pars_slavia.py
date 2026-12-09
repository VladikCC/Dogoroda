from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url="https://slavia.by/search/",
    query_param="q",
    cards=".catalog-list__item",
    title_link=".name a",
    prices=".price-value",
    ignore_price="div, i.nbrb-icon, del, s",
    image=".image[data-bg]",
    card_class="catalog-list__item",
)

parse_slavia = partial(parse_html_shop, "slavia", SEARCH)
