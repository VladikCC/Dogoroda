from functools import partial

from ..offers import parse_offer_feed
from ..ok_search import ok_search_offers


parse_instrument = partial(parse_offer_feed, "instrument", "https://instrument.by", ok_search_offers)
