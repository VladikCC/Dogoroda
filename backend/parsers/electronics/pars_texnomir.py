from functools import partial

from ..offers import parse_offer_feed, tecno_offers


parse_texnomir = partial(parse_offer_feed, 'texnomir', 'https://texnomir.by', tecno_offers)
