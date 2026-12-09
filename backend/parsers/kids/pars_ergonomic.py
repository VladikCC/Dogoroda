from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_ergonomic = partial(parse_offer_feed, "ergonomic", "https://ergonomic.by", woo_offers)
