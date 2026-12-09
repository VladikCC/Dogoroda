from bs4 import BeautifulSoup

from .offers import Offer, get_json


def ok_search_offers(base, query):
    data = get_json("POST", base + "/template/find/extended", data={
        "findtext": query,
        "charset": "utf-8",
        "page_num": 1,
        "page_size": 20,
        "sort": "",
    })
    soup = BeautifulSoup(data.get("content") or "", "lxml")
    for card in soup.select('[itemprop="itemListElement"]'):
        link = card.select_one('a[itemprop="url"][href]')
        name = link.select_one('[itemprop="name"]') if link else None
        price = card.select_one(".ok-product__price-new") or card.select_one(".ok-product__price-main")
        if name is None or price is None:
            continue
        image = card.select_one('img[itemprop="image"]')
        price_text = price.get_text(" ", strip=True).removesuffix("руб.коп.").strip()
        yield Offer(name.get_text(" ", strip=True), price_text, link["href"],
                    (image.get("src") or "") if image else "")
