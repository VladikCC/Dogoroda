from functools import partial
import re

from ..offers import parse_offer_feed, woo_offers


def catalog(base, query):
    # The Woo search index contains titles, while the game type lives in
    # categories. Keep the original query for the subsequent local filter.
    platform = re.fullmatch(r'игр[аы] (?:для )?(ps[345])', query, re.I)
    return woo_offers(base, platform[1] if platform else query, per_page=16)


parse_magicgames = partial(parse_offer_feed, "magicgames", "https://www.magicgames.by", catalog)
