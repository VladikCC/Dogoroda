from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://goldkapriz.by/search',
    query_param='title',
    cards='.jewelry-card__wrapper',
    title_link='a.jewelry-card__top',
    prices='.jewelry-card__price',
    title_text='.jewelry-card__title',
    image='img.jewelry-card__icon',
)

parse_goldkapriz = partial(parse_html_shop, 'goldkapriz', SEARCH)
