from functools import partial

from ..offers import parse_offer_feed, woo_offers

parse_santehnikaplus = partial(parse_offer_feed, "santehnikaplus", "https://santehnikaplus.by", woo_offers)
