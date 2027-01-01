from json import JSONDecodeError

from .core import HtmlSearch, parse_html_shop
from .offers import parse_offer_feed, tecno_offers


def product_card_search(url):
    """Shared listing layout with separate mobile and desktop currency labels."""
    return HtmlSearch(
        url=url,
        query_param="term",
        cards=".product-card[data-product-id]:has(.js-add-product-to-cart:not([disabled]))",
        title_link=".product-card-title",
        prices=".product-card-price",
        ignore_price="del, s, .d-md-none",
        image="img",
        card_class="product-card",
        page_limit=50,
    )


def parse_product_cards(shop_id, shop, query, fuzzy_search=True, inaccuracy=10):
    try:
        return parse_offer_feed(shop_id, shop.url.removesuffix("/search"), tecno_offers,
                                query, fuzzy_search, inaccuracy)
    except JSONDecodeError:
        # Some storefront versions serve a normal HTML listing instead.
        return parse_html_shop(shop_id, shop, query, fuzzy_search, inaccuracy)
