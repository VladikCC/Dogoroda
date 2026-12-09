from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_hifi = partial(parse_offer_feed, "hifi", "https://hi-fi.by", partial(woo_offers, per_page=16))
