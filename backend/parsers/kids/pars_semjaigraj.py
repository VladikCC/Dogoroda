from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    "https://www.semjaigraj.by/catalog", "search",
    ".search-results .product-wrapper:has(a.product-buy)", ".product-name a", ".product-price",
    ignore_price="del, s, .product-old-price", image="img.mg-product-image", card_class="search-results",
)
parse_semjaigraj = partial(parse_html_shop, "semjaigraj", SEARCH)
