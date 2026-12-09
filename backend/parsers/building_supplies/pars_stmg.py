from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://stmg.by/index.php',
    query_param='search',
    cards='.product-thumb',
    title_link='h4 a',
    prices='[itemprop="price"]:has(+ [itemprop="priceCurrency"][content="BYN"])',
    params=(('route', 'product/search'),),
)

parse_stmg = partial(parse_html_shop, 'stmg', SEARCH)
