from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://tonometr.by/index.php',
    query_param='search',
    cards='.row:has(> .name-actions)',
    title_link='div.name a',
    prices='.price',
    params=(('route', 'product/search'),),
    image='.image img',
    path_categories=(('/tonometry/komplektuyushie-k-tonometram/', 'Комплектующие для тонометра'),),
)

parse_tonometr = partial(parse_html_shop, 'tonometr', SEARCH)
