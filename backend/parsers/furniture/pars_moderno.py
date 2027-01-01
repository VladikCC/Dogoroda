from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    "https://moderno.by/search", "s",
    "article.js-product-miniature", 'h3.s_title_block a[itemprop="url"]',
    '.product-price-and-shipping [itemprop="price"]',
    image="img.front-image", card_class="js-product-miniature",
    page_limit=100,
)
parse_moderno = partial(parse_html_shop, "moderno", SEARCH)
