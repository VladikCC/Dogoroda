from functools import partial

from ..offers import parse_offer_feed, woo_offers

parse_molodechnomebel = partial(parse_offer_feed, "molodechnomebel", "https://molodechnomebel.by", woo_offers)
