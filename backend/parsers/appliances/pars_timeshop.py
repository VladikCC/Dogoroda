from functools import partial

from ..offers import parse_offer_feed, tecno_offers


parse_timeshop = partial(parse_offer_feed, "timeshop", "https://time-shop.by", tecno_offers)
