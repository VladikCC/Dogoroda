from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_dveritut = partial(parse_offer_feed, "dveritut", "https://dveritut.by", woo_offers)
