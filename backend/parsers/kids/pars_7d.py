import ssl
from pathlib import Path

import requests

from ..core import HtmlSearch, parse_html_shop

SEARCH = HtmlSearch(
    'https://7d.by/search', 'query',
    '.ms2_product', 'a[href]:not(.text-center)', '.ms2_form .price',
    image='.image img', split_cents=True,
)


class SevenDaysAdapter(requests.adapters.HTTPAdapter):
    def init_poolmanager(self, *args, **kwargs):
        # 7d.by sends only the leaf. Complete the chain up to a trusted root.
        # https://secure.globalsign.com/cacert/gsgccr6alphasslca2025.crt
        context = ssl.create_default_context(cafile=requests.certs.where())
        context.verify_flags &= ~ssl.VERIFY_X509_PARTIAL_CHAIN
        context.load_verify_locations(cafile=Path(__file__).with_name("gsgccr6alphasslca2025.pem"))
        super().init_poolmanager(*args, ssl_context=context, **kwargs)


def parse_7d(search_name, fuzzy_search=True, inaccuracy=10):
    with requests.Session() as session:
        session.mount("https://7d.by/", SevenDaysAdapter())
        return parse_html_shop("7d", SEARCH, search_name, fuzzy_search, inaccuracy, session=session)
