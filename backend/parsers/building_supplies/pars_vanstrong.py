from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_vanstrong = partial(parse_offer_feed, 'vanstrong', 'https://vanstrong.by', woo_offers)
