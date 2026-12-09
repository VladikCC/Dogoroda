from functools import partial

from ..offers import parse_offer_feed, tecno_offers


parse_tecno = partial(parse_offer_feed, "tecno", "https://www.tecno.by", tecno_offers)
