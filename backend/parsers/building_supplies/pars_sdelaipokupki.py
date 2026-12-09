from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    "https://sdelai-pokupki.by/store", "q",
    ".spc-card", "a.spc-card__title", ".spc-card__price-value",
    image="img.spc-card__image", ignore_price=".spc-card__unit",
)

parse_sdelaipokupki = partial(parse_html_shop, "sdelaipokupki", SEARCH)
