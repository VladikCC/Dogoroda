from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://medprostor.by/search/',
    query_param='q',
    cards='.tabloid',
    title_link='a.name',
    prices='a.price',
    ignore_price='noindex, .measure, s, del',
    image='a.picture img, img',
)

parse_medprostor = partial(parse_html_shop, "medprostor", SEARCH)
