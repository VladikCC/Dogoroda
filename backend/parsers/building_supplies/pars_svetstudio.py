import re
from urllib.parse import quote
from urllib.request import Request, urlopen

from ..core import HEADERS, HtmlSearch, html_fragment


SEARCH = HtmlSearch(
    url="https://svetstudio.by/search",
    query_param="s",
    cards=".pad:has(> .catalog__item-wrapper)",
    title_link="a[href]",
    title_text="h4.head",
    prices=".catalog__item-prise",
    ignore_price=".catalog__item-prise-label, del, s",
)


def parse_svetstudio(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        raise ValueError("[svetstudio] Название товара не может быть пустым")
    # The server redirects uppercase escapes to lowercase, which requests encodes back to uppercase.
    encoded = re.sub(r"%[0-9A-F]{2}", lambda match: match[0].lower(), quote(query, safe=""))
    request = Request(f"{SEARCH.url}?s={encoded}", headers=HEADERS)
    with urlopen(request, timeout=10) as response:
        return html_fragment("svetstudio", query, SEARCH, response.read(), fuzzy_search, inaccuracy)
