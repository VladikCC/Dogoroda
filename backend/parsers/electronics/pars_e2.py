from functools import partial

from ..offers import cms_offers, parse_offer_feed


parse_e2 = partial(parse_offer_feed, "e2", "https://e2.by", cms_offers)
