from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    "https://medicalmarket.by/search/", "q",
    ".productTable:has(a.addCart)", ".productColText a.name", "a.price",
    image="a.picture img", card_class="productTable", ignore_price=".measure, .oldPrice, del, s",
)
parse_medicalmarket = partial(parse_html_shop, "medicalmarket", SEARCH)
