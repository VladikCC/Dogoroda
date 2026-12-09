from functools import partial

from ..offers import parse_offer_feed, woo_offers


parse_toras = partial(parse_offer_feed, 'toras', 'https://toras.by', woo_offers)
