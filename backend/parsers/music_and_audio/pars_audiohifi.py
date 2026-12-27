from functools import partial
from urllib.parse import urlsplit

import requests

from ..offers import parse_offer_feed, woo_offers


BASE = "https://audiohifi.by"
parse_audiohifi = partial(parse_offer_feed, "audiohifi", BASE, partial(woo_offers, prefer_preview=True))


def fetch_photo(product_url, image_url):
    # Only the shop's own uploads linked by a saved product are eligible.
    if not product_url or not image_url or not product_url.startswith(BASE + "/"):
        return None
    if not image_url.startswith(BASE + "/wp-content/uploads/"):
        return None
    if ".." in urlsplit(image_url).path or "\\" in image_url:
        return None
    try:
        with requests.get(image_url, headers={"Referer": product_url}, timeout=(3, 6),
                          allow_redirects=False, stream=True) as response:
            mime = response.headers.get("Content-Type", "").split(";")[0].lower()
            if response.status_code != 200 or mime not in {"image/jpeg", "image/png", "image/webp", "image/avif"}:
                return None
            data = bytearray()
            for chunk in response.iter_content(65536):
                data.extend(chunk)
                if len(data) > 4 * 1024 * 1024:
                    return None
            if data:
                return bytes(data), mime
    except requests.RequestException:
        return None
    return None
