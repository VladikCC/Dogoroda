from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://zhu-zhu.by/search-results',
    query_param='query',
    cards='.ms2_form',
    title_link='a:has(.msProd-name)',
    prices='.col-pr-2',
    title_text='.msProd-name',
    ignore_price='.old_price, del, s',
    image='.thumbs_preview',
)

parse_zhuzhu = partial(parse_html_shop, 'zhuzhu', SEARCH)
