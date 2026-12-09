from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url="https://estet.by/",
    query_param="s",
    cards=".woo-entry-inner",
    title_link=".title a",
    prices=(".price ins .amount", ".price .amount"),
    image="img.woo-entry-image-main",
    params=(("post_type", "product"),),
    card_class="woo-entry-inner",
)


parse_estet = partial(parse_html_shop, "estet", SEARCH)
