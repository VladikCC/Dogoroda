from functools import partial

from ..product_card import parse_product_cards, product_card_search

SEARCH = product_card_search("https://justmobile.by/search")
parse_justmobile = partial(parse_product_cards, "justmobile", SEARCH)
