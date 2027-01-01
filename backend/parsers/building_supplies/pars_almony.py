from functools import partial

from ..core import HtmlSearch
from ..paged import parse_paged_shop

SEARCH = HtmlSearch(
    "https://almony.by/search/", "q",
    ".productTable:has(a.addCart)", ".productColText a.name", "a.price",
    params=(("SORT_TO", "90"),), image="a.picture img", card_class="productTable",
)
parse_almony = partial(parse_paged_shop, "almony", SEARCH)
