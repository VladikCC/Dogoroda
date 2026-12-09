from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://t-tech.by/index.php', 'search',
    '.products__content', 'a[href]:has(img)', '.products__price-full',
    params=(('route', 'product/search'),),
    title_text='.products__name',
    split_cents=True,
)

parse_ttech = partial(parse_html_shop, "ttech", SEARCH)
