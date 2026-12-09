from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://stroybaza.by/search/',
    query_param='q',
    cards='.catalog-item-card',
    title_link='.catalog-item-link',
    prices='[itemprop="price"]',
    title_text='[itemprop="name"]',
    image='.item_img',
)

parse_stroybaza = partial(parse_html_shop, 'stroybaza', SEARCH)
