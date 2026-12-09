from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_homelight = partial(parse_offer_feed, "homelight", "https://homelight.by", woo_offers)
