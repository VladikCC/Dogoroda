from functools import partial

from ..offers import parse_offer_feed, woo_offers

parse_newdesign = partial(parse_offer_feed, "newdesign", "https://new-design.by", woo_offers)
