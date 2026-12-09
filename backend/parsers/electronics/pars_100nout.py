from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_100nout = partial(parse_offer_feed, "100nout", "https://100nout.by", partial(woo_offers, per_page=15))
