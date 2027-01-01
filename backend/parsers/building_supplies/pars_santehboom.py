from functools import partial

from ..product_card import parse_product_cards, product_card_search

SEARCH = product_card_search("https://santehboom.by/search")
parse_santehboom = partial(parse_product_cards, "santehboom", SEARCH)
