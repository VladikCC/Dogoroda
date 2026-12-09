from functools import partial

from ..offers import parse_offer_feed
from ..ok_search import ok_search_offers


parse_interfoto = partial(parse_offer_feed, "interfoto", "https://interfoto.by", ok_search_offers)
