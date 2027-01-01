from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://belkniga.by/search/', 'q',
    '.catalog_item_wrapp', '.item-title a', '.cost .price[data-currency="BYN"][data-value]',
    image='.image_wrapper_block img', price_attr='data-value',
    author_selector='.properties__item:has(> .properties__title:-soup-contains("Автор")) > .properties__value',
)

parse_belkniga = partial(parse_html_shop, "belkniga", SEARCH)
