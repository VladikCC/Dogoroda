from functools import partial

from bs4 import BeautifulSoup

from ..offers import Offer, get_json, parse_offer_feed


def mebio_offers(base, query):
    payload = get_json("POST", base + "/assets/components/msearch2/action.php", data={
        "action": "search",
        "key": "271efec714901436436106d50c098d8b3db3b43f",
        "pageId": 79,
        "query": query,
    })
    for row in (payload.get("data") or {}).get("results") or []:
        if not row.get("url") or not row.get("value"):
            continue
        card = BeautifulSoup(row.get("label") or "", "lxml")
        price = card.select_one(".now-price")
        image = card.select_one(".product-search__img img")
        if price is not None:
            yield Offer(row["value"], price.get_text(" ", strip=True), row["url"],
                        (image.get("src") or "") if image else "", row.get("id"))


parse_mebio = partial(parse_offer_feed, "mebio", "https://mebio.by", mebio_offers)
