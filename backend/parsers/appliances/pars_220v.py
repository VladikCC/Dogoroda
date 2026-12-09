from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_220v = partial(parse_offer_feed, "220v", "https://220v.by", woo_offers)
