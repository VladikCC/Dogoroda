from functools import partial

from ..core import HtmlSearch, parse_html_shop


SEARCH = HtmlSearch(
    url='https://tempus.by/search/',
    query_param='q',
    cards='article.msh-card',
    title_link='a.msh-card__name',
    prices='.msh-card__price',
    title_attr='title',
    card_class="msh-card",
    catalog_redirect=True,
)

parse_tempus = partial(parse_html_shop, 'tempus', SEARCH)
