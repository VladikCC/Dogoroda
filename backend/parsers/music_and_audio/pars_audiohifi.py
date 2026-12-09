from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_audiohifi = partial(parse_offer_feed, "audiohifi", "https://audiohifi.by", woo_offers)
