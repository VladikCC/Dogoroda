from functools import partial

from ..offers import parse_offer_feed, tecno_offers


parse_teono = partial(parse_offer_feed, "teono", "https://www.teono.by", tecno_offers)
