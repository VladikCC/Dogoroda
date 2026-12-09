from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url="https://belconsole.by/find_tips/",
    query_param="findtext",
    cards=".BlockItemTips",
    title_link="a.titleTips",
    prices=".itemPriceTips .FirstPrice",
    image="img.iconItemTips",
)

parse_belconsole = partial(parse_html_shop, "belconsole", SEARCH)
