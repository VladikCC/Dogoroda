from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://laminate.by/catalog/',
    query_param='q',
    cards='.catalog_item_wrapp',
    title_link='a.js-notice-block__title',
    prices='[itemprop="priceCurrency"][content="BYN"] + [itemprop="price"]',
    image='img[data-src]',
)

parse_laminate = partial(parse_html_shop, "laminate", SEARCH)
