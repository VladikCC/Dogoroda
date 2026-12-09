from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_3db = partial(parse_offer_feed, "3db", "https://3db.by", woo_offers)
