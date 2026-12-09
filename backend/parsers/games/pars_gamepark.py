from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_gamepark = partial(parse_offer_feed, "gamepark", "https://gamepark.by", partial(woo_offers, per_page=12))
