from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://gomeldrev.by/',
    query_param='s',
    cards='.box_product_img',
    title_link='a.woocommerce-LoopProduct-link',
    prices=('.price ins .notranslate', '.price .notranslate'),
    params=(('post_type', 'product'),),
)

parse_gomeldrev = partial(parse_html_shop, 'gomeldrev', SEARCH)
