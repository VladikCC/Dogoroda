from unittest import TestCase
from unittest.mock import Mock, patch

import requests

import main
from parsers import SHOP_PARSERS
from parsers.offers import LimitedOffers, tecno_offers
from parsers.paged import PageBatch


def listing(n, last):
    base = "https://mamashop.by/catalog/?q=Sony"
    html = f"""<div class="product-item">
        <h3 class="product-item-title"><a href="/item/{n}">Sony {n}</a></h3>
        <span class="product-item-price-current">15 руб.</span></div>"""
    if n < last:
        html += f'<a href="?q=Sony&PAGEN_2={n+1}">Next</a><a href="?q=Sony&PAGEN_2={last}">Last</a>'
    html += '<a href="https://elsewhere.by/catalog/?q=Sony&PAGEN_2=999">Wrong site</a>'
    return Mock(content=html.encode(), url=base)


class ContinuationTests(TestCase):
    def test_removed_shops(self):
        self.assertFalse({"ashop", "stroimaterial"} & SHOP_PARSERS.keys())

    @patch("parsers.core.save_products", new=list)
    @patch("parsers.paged.requests.request")
    def test_follow_to_end_with_overlap(self, request):
        def load(*args, params, **kwargs):
            n = params.get("PAGEN_2", 1)
            return listing(n, 8)
        request.side_effect = load
        parser = SHOP_PARSERS["mamashop"]
        first = parser("Sony", preview=True)
        self.assertEqual(first.next_page, 2)
        self.assertFalse(first.failed)
        self.assertEqual(request.call_count, 1)
        second = parser("Sony", page=first.next_page)
        self.assertEqual(second.next_page, 7)
        third = parser("Sony", page=second.next_page)
        self.assertFalse(third.incomplete)
        self.assertEqual([r["title"] for r in first + second + third], [f"Sony {i}" for i in range(1, 9)])
        self.assertEqual(request.call_count, 8)

    @patch("parsers.core.save_products", new=list)
    @patch("parsers.paged.requests.request")
    def test_missing_page_does_not_discard_successes(self, request):
        def load(*args, params, **kwargs):
            n = params.get("PAGEN_2", 1)
            if n == 3:
                raise requests.Timeout()
            return listing(n, 5)
        request.side_effect = load
        rows = SHOP_PARSERS["mamashop"]("Sony")
        self.assertTrue(rows.failed)
        self.assertEqual(rows.next_page, 3)
        self.assertEqual(len(rows), 4)

    def test_api_distinguishes_continuation_and_limit_from_error(self):
        offer = Mock(id=None, title="Sony", price=15, currency="BYN",
                     img_url=None, product_url="https://example.com/sony",
                     shop_name="tecno", facts=None)
        for count in (0, LimitedOffers.source_limit - 1, LimitedOffers.source_limit):
            with self.subTest(count=count):
                parsers = {
                    "mamashop": Mock(return_value=PageBatch([], 6, False)),
                    "tecno": Mock(return_value=LimitedOffers([offer] * count)),
                }
                with patch.dict(SHOP_PARSERS, parsers):
                    response = main.find_stuff("Sony", "mamashop-tecno", True, 10)
                self.assertEqual(response.next_pages, {"mamashop": 6})
                if count == LimitedOffers.source_limit:
                    self.assertEqual(response.limited_shops, ["tecno"])
                else:
                    self.assertFalse(hasattr(response, "limited_shops"))
                self.assertFalse(hasattr(response, "failed_shops"))

    @patch("parsers.offers.get_json")
    def test_supplemental_feed_respects_original_stock_and_deduplicates(self, get):
        def item(i, stock=1):
            return dict(id=i, title=f"Телевизор Samsung {i}", productUrl=f"/{i}", price=150, stock=stock)
        get.side_effect = [[item(1, 2)] + [item(i) for i in range(2, 51)],
                           [item(1), item(2), item(51)]]
        rows = tecno_offers("https://justmobile.by", "Samsung")
        self.assertEqual([r.product_id for r in rows], list(range(2, 52)))
        self.assertEqual(rows.source_limit, 50)
        self.assertEqual(get.call_count, 2)
