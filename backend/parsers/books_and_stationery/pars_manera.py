from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url="https://manera.by/catalogs-search",
    query_param="search_word",
    cards="article.one_item_list",
    title_link=":scope > a",
    title_text=".item_name_list",
    prices=".price-def b > i",
)

parse_manera = partial(parse_html_shop, "manera", SEARCH)
