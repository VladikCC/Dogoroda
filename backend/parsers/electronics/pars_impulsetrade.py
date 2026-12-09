from functools import partial

from ..offers import cms_offers, parse_offer_feed


parse_impulsetrade = partial(parse_offer_feed, "impulsetrade", "https://impulsetrade.by", cms_offers)
