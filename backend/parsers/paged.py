"""Bounded parallel loading for stores with numbered links to the last page."""
from concurrent.futures import ThreadPoolExecutor
from time import monotonic

import requests
from bs4 import BeautifulSoup
from lxml import etree

from .core import HEADERS, html_search_products, listing_pages, save_html_products
from .offers import PartialOffers


def listing_fragment(content, card_class):
    # Keep pagination and product blocks, skipping menus and embedded Bitrix scripts.
    tree = etree.HTML(content, parser=etree.HTMLParser(encoding="utf-8"))
    if tree is None:
        return BeautifulSoup("", "lxml")
    nodes = tree.xpath(
        "//div[contains(concat(' ',normalize-space(@class),' '),$token)]"
        " | //a[contains(@href,'PAGEN_') or contains(@href,'page=')]",
        token=f" {card_class} ",
    )
    return BeautifulSoup("".join(etree.tostring(node, method="html", encoding="unicode",
                                              with_tail=False) for node in nodes), "lxml")


class PageBatch(list):
    """The next page is separate from network or parsing errors."""
    def __init__(self, rows, next_page, failed):
        super().__init__(rows)
        self.next_page = next_page
        self.failed = failed
        self.incomplete = bool(next_page or failed)


def parse_paged_shop(shop_id, shop, search_name, fuzzy_search=True, inaccuracy=10, *, page=1, preview=False):
    query = search_name.strip()
    if not query:
        raise ValueError(f"[{shop_id}] Название товара не может быть пустым")
    fields = {**dict(shop.params), shop.query_param: query}
    slow = shop_id in ("4mobile", "mamashop")
    deadline = monotonic() + 16
    key = "page" if shop_id == "4mobile" else "PAGEN_2"

    def load(number):
        params = fields if number == 1 else {**fields, key: number}
        remaining = deadline - monotonic()
        if remaining <= 0:
            return None
        try:
            response = requests.request("GET", shop.url, headers=HEADERS, params=params,
                                        timeout=min(10 if slow or number == 1 else 6, remaining))
            response.raise_for_status()
        except requests.RequestException:
            if number == page:
                raise
            return None
        soup = listing_fragment(response.content, shop.card_class)
        if shop_id == "4mobile" and not soup.select_one(shop.cards) and "Товары отсутствуют".encode() in response.content:
            return [], None, []
        pages = list(listing_pages(soup, response.url, shop, query))
        links = frozenset(a.get("href") for a in soup.select(shop.title_link) if a.get("href"))
        rows = html_search_products(shop_id, shop, query, soup, response.url, fuzzy_search, inaccuracy)
        return pages, links, rows

    pages, links, rows = load(page)
    key = next((name for name, n in pages if n == page + 1), None)
    if not key:
        saved = save_html_products(shop, rows)
        if page > 1 and links == frozenset():
            return PageBatch(saved, page, True)
        return saved
    if slow and preview:
        return PageBatch(save_html_products(shop, rows), page + 1, not links)
    products = {row["shop_product_id"]: row for row in rows}
    seen = {links}
    last = max(n for name, n in pages if name == key)
    partial = not links
    start = page + 1
    limit = page + 4 if slow else 32
    retry = None
    with ThreadPoolExecutor(max_workers=3 if slow else 5) as pool:
        while start <= min(last, limit) and monotonic() < deadline:
            end = min(last, limit)
            for number, result in enumerate(pool.map(load, range(start, end + 1)), start):
                # 4mobile may count pages that only contain discontinued products.
                if result is not None and result[1] is None:
                    last = number - 1
                    break
                if result is None or not result[1] or result[1] in seen:
                    partial = True
                    retry = retry or number
                    continue
                pages, links, rows = result
                seen.add(links)
                last = max([last] + [n for name, n in pages if name == key])
                for row in rows:
                    products.setdefault(row["shop_product_id"], row)
            start = end + 1
    saved = save_html_products(shop, list(products.values()))
    if slow:
        return PageBatch(saved, retry or (start if start <= last else None), partial)
    return PartialOffers(saved) if partial or start <= last else saved
