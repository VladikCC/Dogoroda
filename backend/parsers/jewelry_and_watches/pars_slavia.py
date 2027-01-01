from functools import partial

from ..core import HtmlSearch
from ..paged import parse_paged_shop


SEARCH = HtmlSearch(
    url="https://slavia.by/catalog/search.php",
    query_param="q", params=(("ajax", "Y"),),
    cards=".catalog-list__item",
    title_link=".name a",
    prices=".price-value",
    ignore_price="div, i.nbrb-icon, del, s",
    image=".image[data-bg]",
    card_class="catalog-list__item",
)

parse_slavia = partial(parse_paged_shop, "slavia", SEARCH)
