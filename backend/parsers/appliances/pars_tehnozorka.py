from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_tehnozorka = partial(parse_offer_feed, "tehnozorka", "https://tehno-zorka.by", woo_offers)
