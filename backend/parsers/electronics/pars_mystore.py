from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_mystore = partial(
    parse_offer_feed, "mystore", "https://my-store.by", partial(woo_offers, namespace="wc/store", per_page=30),
)
