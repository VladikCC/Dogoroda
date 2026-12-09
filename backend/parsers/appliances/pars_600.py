from concurrent.futures import ThreadPoolExecutor

from bs4 import BeautifulSoup
import requests

from database.db_config import save_products
from ..core import HEADERS, HtmlSearch, html_search_products, shop_url
from ..matching import matches_search


COFFEE_PRODUCT = HtmlSearch(
    "https://600.by/imsearch.php", "search",
    ".imProductListCard", ".imProductListName a", ".imProductListPrice",
    image=".imProductListImage", background_image=True,
)


def parse_600(search_name, fuzzy_search=True, inaccuracy=10):
    query = search_name.strip()
    if not query:
        return []
    response = requests.get(COFFEE_PRODUCT.url, params={"search": query}, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml")
    links = {}
    for link in soup.select(".imSearchPageResult h3 a[href]"):
        title = link.get_text(" ", strip=True).partition(" - Ремонт")[0]
        if matches_search(query, title, fuzzy_search, inaccuracy):
            url = shop_url(response.url, link["href"])
            if url and url.startswith("https://600.by/"):
                links[url] = None

    def load_product(url):
        try:
            page = requests.get(url, headers=HEADERS, timeout=8)
            page.raise_for_status()
        except requests.RequestException:
            return None
        return page.url, BeautifulSoup(page.content, "lxml")

    products = []
    seen = set()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for detail in pool.map(load_product, list(links)[:12]):
            if detail is None:
                continue
            url, page = detail
            for card in page.select(COFFEE_PRODUCT.cards):
                link = card.select_one(COFFEE_PRODUCT.title_link)
                if link is None or shop_url(url, link.get("href", "")) != url or url in seen:
                    card.decompose()
            matches = html_search_products(
                "600", COFFEE_PRODUCT, query, page, url, fuzzy_search, inaccuracy,
            )
            if matches:
                seen.add(url)
                products.extend(matches)
    return save_products(products)
