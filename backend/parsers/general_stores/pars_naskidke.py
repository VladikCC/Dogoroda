from functools import partial

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://xn----7sbnenlcs2b.xn--90ais/поиск.html', 'q',
    'div.product:has(> .product-desc)', '.product-title a', ('.ls-row__price strong', '.product-desc .product-price strong'),
    image='.product-image img',
    detail_image='meta[property="og:image"][content]',
    detail_prefixes=("https://на-скидке.бел/лот/", "https://xn----7sbnenlcs2b.xn--90ais/лот/"),
)

parse_naskidke = partial(parse_html_shop, "naskidke", SEARCH)
