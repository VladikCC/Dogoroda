from urllib.request import HTTPRedirectHandler, Request, build_opener

import requests
from bs4 import BeautifulSoup

from ..core import HEADERS, HtmlSearch, save_html_search_results, shop_url
from ..offers import Offer, save_offers


SEARCH = HtmlSearch(
    url='https://zmfshop.by/',
    query_param='s',
    cards='.product:has(.product-details-container)',
    title_link='.product-title a',
    prices=('.price ins .amount', '.price .amount'),
    params=(('post_type', 'product'),),
)

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def parse_zmfshop(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        return []
    response = requests.request("GET", SEARCH.url, headers=HEADERS, timeout=10,
                                params={**dict(SEARCH.params), "s": query}, allow_redirects=False)
    response.raise_for_status()
    if response.status_code not in (301, 302, 303, 307, 308):
        soup = BeautifulSoup(response.content, "lxml")
        return save_html_search_results("zmfshop", SEARCH, query, soup, response.url, fuzzy_search, inaccuracy)

    # A sole product redirects to a lowercase percent-encoded slug. Normalizing
    # escapes to uppercase causes a loop. Use the store's exact path once.
    url = shop_url(SEARCH.url, response.headers.get("Location", ""), product=True)
    if not url or not url.startswith(SEARCH.url + "catalog/"):
        raise ValueError("Unexpected product redirect")
    with build_opener(NoRedirect()).open(Request(url, headers=HEADERS), timeout=10) as page:
        soup = BeautifulSoup(page.read(), "lxml")
    title = soup.select_one("h1")
    amount = soup.select_one(".summary .price ins .amount") or soup.select_one(".summary .price .amount")
    if not title or not amount or amount.find_parent("del") or soup.select_one(".summary .out-of-stock"):
        return []
    image = soup.select_one('meta[property="og:image"]')
    product = Offer(title.get_text(" ", strip=True), amount.get_text(" ", strip=True), url,
                    image.get("content", "") if image else "")
    return save_offers("zmfshop", SEARCH.url, query, [product], fuzzy_search, inaccuracy)
