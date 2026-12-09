from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_magicgames = partial(
    parse_offer_feed, "magicgames", "https://www.magicgames.by", partial(woo_offers, per_page=16),
)
