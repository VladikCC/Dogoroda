from functools import partial
import re

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://swisstime.by/search/',
    query_param='q',
    cards='.st-card',
    title_link='.st-card__link',
    prices='.st-card__price:not(.st-card__price_old)',
    title_text=('.st-card__brand', '.st-card__model'),
    image='.st-card__img',
    card_class="st-card",
    reference_pattern=re.compile(r'(?:/|_)([a-z]\d{8,13})/?$', re.I),
)

parse_swisstime = partial(parse_html_shop, 'swisstime', SEARCH)
