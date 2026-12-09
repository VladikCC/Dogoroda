from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_smartlamp = partial(parse_offer_feed, 'smartlamp', 'https://smartlamp.by', woo_offers)
