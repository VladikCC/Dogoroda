from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    url="https://kramba.by/search",
    query_param="q",
    cards="a.sr-lot[href*='/lot/']",
    title_link=":scope",
    title_text=":scope > span",
    prices=":scope > b",
    detail_image='#galMain img[src]:not([src*="/no-photo."])',
    detail_prefixes=("https://kramba.by/lot/",),
)

parse_kramba = partial(parse_html_shop, "kramba", SEARCH)
