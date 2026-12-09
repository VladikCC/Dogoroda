from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_techno = partial(parse_offer_feed, "techno", "https://techno.by", woo_offers)
