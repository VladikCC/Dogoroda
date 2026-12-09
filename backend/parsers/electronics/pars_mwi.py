from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_mwi = partial(parse_offer_feed, "mwi", "https://mwi.by", woo_offers)
