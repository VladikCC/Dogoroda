from collections import Counter
from functools import partial
import re

from ..offers import Offer, get_json, parse_offer_feed


TRANSLITERATION = dict(zip(
    map(ord, "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"),
    ("a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l",
     "m", "n", "o", "p", "r", "s", "t", "u", "f", "h", "c", "ch", "sh",
     "sch", "", "y", "", "e", "yu", "ya"),
))


def kushetka_offers(base, query):
    data = get_json("GET", base + "/api/content")
    used_slugs = Counter()
    # The catalog assigns suffixes to duplicate names in the feed's order.
    for row in data["products"]:
        title = row.get("name") or ""
        slug_base = re.sub(r"[^a-z0-9]+", "-", title.lower().translate(TRANSLITERATION)).strip("-")[:80] or "tovar"
        used_slugs[slug_base] += 1
        count = used_slugs[slug_base]
        slug = f"{slug_base}-{count}" if count > 1 else slug_base

        image = next(iter(row.get("images") or []), row.get("image")) or ""
        if image.startswith("/api/image/"):
            image = "/img/" + image.removeprefix("/api/image/")
        yield Offer(title, row.get("price"), "/tovar/" + slug, image, row.get("id"))


parse_kushetka_home = partial(parse_offer_feed, "kushetkahome", "https://kushetka-home.by", kushetka_offers)
