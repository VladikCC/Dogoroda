from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://gamestore.by/poisk/',
    query_param='searchword',
    cards='.promo__item',
    title_link='a.promo__title',
    prices='[itemprop="price"]',
    image='img.js_shop_img',
)

parse_gamestore = partial(parse_html_shop, 'gamestore', SEARCH)
