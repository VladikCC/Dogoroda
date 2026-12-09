from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://www.oma.by/search/', 'q',
    '.product-item.js-search-product', '.product-item_img-box a', ':scope',
    title_text='img.catlg_list_img',
    title_attr='alt',
    image='img.catlg_list_img',
    price_attr='data-ga-product-price',
    drop_query=True,
)

parse_oma = partial(parse_html_shop, "oma", SEARCH)
