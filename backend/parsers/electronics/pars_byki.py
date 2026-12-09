from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_byki = partial(parse_offer_feed, "byki", "https://byki.by", woo_offers)
