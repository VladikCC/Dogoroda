from functools import partial
import json

from bs4 import BeautifulSoup, SoupStrainer
import requests

from ..core import HEADERS
from ..offers import Offer, parse_offer_feed


FLOORING = {
    "carp": "Ковролин",
    "lam": "Ламинат",
    "lin": "Линолеум",
    "vin": "Виниловый пол",
}


def centrpol_offers(base, query):
    response = requests.get(base + "rezultatyi-poiska", params={"search": query},
                            headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "lxml", parse_only=SoupStrainer("script", id="v2data"))
    script = soup.find("script")
    if script is None:
        return
    for row in json.loads(script.string)["items"]:
        title = " ".join(part for part in (FLOORING.get(row.get("ff")), row.get("b"), row.get("n")) if part)
        yield Offer(title, row.get("p"), row.get("u") or "", row.get("img") or "", row.get("i"))


parse_centrpol = partial(parse_offer_feed, "centrpol", "https://centrpol.by/", centrpol_offers)
