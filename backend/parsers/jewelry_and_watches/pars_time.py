from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url="https://time.by/search/",
    query_param="q",
    cards='article.products__item[data-currency="BYN"][data-price]',
    title_link="a.products__link-title",
    prices=":scope",
    price_attr="data-price",
    image=".products__item-image-first",
    card_class="products__item",
)

parse_time = partial(parse_html_shop, "time", SEARCH)
