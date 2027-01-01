import unittest
from unittest.mock import Mock, patch

import requests
from bs4 import BeautifulSoup

from parsers import SHOP_PARSERS
from parsers.core import html_search_products
from parsers.books_and_stationery.pars_officeton import officeton_offers
from parsers.building_supplies.pars_marketsveta import marketsveta_offers


class ProductPhotoTest(unittest.TestCase):
    @patch("parsers.marketplaces.pars_shopby.save_products", side_effect=lambda rows: rows)
    @patch("parsers.marketplaces.pars_shopby.requests.get")
    def test_shopby_photo_is_in_sibling_block(self, get, save):
        get.return_value.text = """
        <div class="ModelList__ModelContentBlock">
          <a class="ModelList__LinkModel"><img src="/phone.webp"></a>
          <div class="ModelList__DescModelBlock">
            <a class="ShopItemList__ViewProduct" href="/phone">Phone</a>
            <div class="PriceBlock__PriceFirst"><span>200</span></div>
          </div>
        </div>"""
        self.assertEqual(SHOP_PARSERS["shopby"]("Phone")[0]["img_url"], "https://shop.by/phone.webp")

    def test_single_photo_and_product_image_instead_of_badge(self):
        cases = {
            "time": """
                <article class="products__item" data-currency="BYN" data-price="10">
                  <div class="products__item-image"><a><img src="/photo.jpg"></a></div>
                  <a class="products__link-title" href="/item">Test</a>
                </article>""",
            "thedoors": """
                <div class="product-layout">
                  <div class="image"><img src="/play.svg"><a><img src="/photo.jpg"></a></div>
                  <div class="product-name"><a href="/item">Test</a></div>
                  <span class="price-new">10</span>
                </div>""",
            "oro": """
                <div class="product-grid">
                  <img src="/badge.svg"><img class="product-grid__img" data-src="/photo.jpg">
                  <a class="product-grid__link_name" href="/item">Test</a>
                  <span class="product-grid__price">10</span>
                </div>""",
        }
        for shop, markup in cases.items():
            with self.subTest(shop=shop):
                config = SHOP_PARSERS[shop].args[1]
                rows = html_search_products(shop, config, "Test", BeautifulSoup(markup, "lxml"),
                                            "https://example.org", False, 10)
                self.assertEqual(rows[0]["img_url"], "https://example.org/photo.jpg")

    @patch("parsers.building_supplies.pars_marketsveta.get_json")
    def test_cdn_path_matches_storefront(self, get_json):
        get_json.return_value = {"data": {"products": [{
            "slug": "lamp", "mainImage": "https://cdn.market-sveta.com/products/products/1/lamp.jpg",
        }]}}
        self.assertEqual(next(marketsveta_offers("https://www.marketsveta.by", "lamp")).image,
                         "/cdn/products/1/lamp.jpg")

    @patch("parsers.books_and_stationery.pars_officeton.requests.get")
    def test_lazy_table_photo(self, get):
        get.return_value.url = "https://www.officeton.by/search/"
        get.return_value.content = b"""
        <div class="group-section"><span class="ttl-txt">Paper</span>
          <div class="js-lazy-table-list"><!--
            <tr data-item="1"><td><a class="pic-link" href="/item">
              <img data-original="/paper.png">
            </a></td></tr>
          --></div>
        </div>"""
        self.assertEqual(next(officeton_offers("https://www.officeton.by", "Paper")).image, "/paper.png")

    @patch("parsers.core.save_products", side_effect=lambda rows: rows)
    @patch("parsers.core.requests.request")
    @patch("parsers.core.requests.get")
    def test_detail_photo_is_optional_and_limited_to_store(self, get, request, save):
        search = Mock(url="https://kramba.by/search", headers={})
        search.content = b"""
          <a class="sr-lot" href="/lot/1"><span>Test</span><b>10 BYN</b></a>
          <a class="sr-lot" href="https://other.example/lot/2"><span>Test</span><b>20 BYN</b></a>
        """
        request.return_value = search
        gallery = Mock(status_code=200, content=b'<div id="galMain"><img src="/photo.jpg"></div>')
        get.side_effect = [gallery, requests.Timeout()]
        products = SHOP_PARSERS["kramba"]("Test")
        self.assertEqual(products[0]["img_url"], "https://kramba.by/photo.jpg")
        self.assertIsNone(products[1]["img_url"])
        get.assert_called_once()
        self.assertIsNone(SHOP_PARSERS["kramba"]("Test")[0]["img_url"])

    @patch("parsers.core.save_products", side_effect=lambda rows: rows)
    @patch("parsers.core.requests.request")
    @patch("parsers.core.requests.get")
    def test_naskidke_reads_photo_only_for_missing_thumbnail(self, get, request, save):
        search = Mock(url="https://на-скидке.бел/", headers={"Content-Type": "text/html; charset=utf-8"},
                      encoding="utf-8")
        search.content = "".join(f"""
          <div class="product"><div class="product-image">{img}</div>
            <div class="product-desc">
              <div class="product-title"><a href="/лот/{i}">Test</a></div>
              <div class="product-price"><strong>20</strong></div>
            </div>
          </div>""" for i, img in enumerate(["", '<img src="/existing.jpg">'])).encode()
        request.return_value = search
        get.return_value = Mock(status_code=200, content=b'<meta property="og:image" content="/detail.jpg">')
        rows = SHOP_PARSERS["naskidke"]("Test")
        self.assertEqual([r["img_url"] for r in rows],
                         ["https://на-скидке.бел/detail.jpg", "https://на-скидке.бел/existing.jpg"])
        get.assert_called_once()

    @patch("parsers.games.pars_7meeples.save_products", side_effect=lambda rows: rows)
    @patch("parsers.games.pars_7meeples.requests.get")
    def test_hidden_dialog_cannot_replace_thumbnail(self, get, save):
        get.return_value.content = b"""
        <div id="allrecords"><div id="rec1">
          <div class="js-product" data-product-lid="1"><span class="js-product-name">Test</span>
            <span class="js-product-price">10</span><img class="js-product-img" src="/test.jpg"></div>
          <div class="js-product t776__product-full" data-product-lid="1">
            <span class="js-product-name">Test</span><span class="js-product-price">10</span></div>
        </div></div>"""
        rows = SHOP_PARSERS["7meeples"]("Test")
        self.assertEqual([r["img_url"] for r in rows], ["https://7meeples.by/test.jpg"])

    @patch("parsers.offers.save_products", side_effect=lambda rows: rows)
    @patch("parsers.offers.get_json")
    def test_audiohifi_prefers_store_preview(self, get_json, save):
        get_json.return_value = [{
            "id": 1, "name": "Test", "permalink": "/product",
            "prices": {"price": "2500", "currency_code": "BYN", "currency_minor_unit": 2},
            "images": [{"src": "/original.jpg", "srcset": "/original.jpg 900w, /preview.webp 600w"}],
        }]
        self.assertEqual(SHOP_PARSERS["audiohifi"]("Test")[0]["img_url"], "https://audiohifi.by/preview.webp")

    @patch("parsers.music_and_audio.pars_audiohifi.requests.get")
    def test_audiohifi_fallback_only_loads_store_uploads(self, get):
        from parsers.music_and_audio.pars_audiohifi import fetch_photo

        page = "https://audiohifi.by/speaker/"
        photo = "https://audiohifi.by/wp-content/uploads/2022/04/speaker.jpg"
        self.assertIsNone(fetch_photo(page, "https://other.example/speaker.jpg"))
        self.assertIsNone(fetch_photo(page, "https://audiohifi.by/other/path.jpg"))
        self.assertIsNone(fetch_photo("https://other.example/product", photo))
        get.assert_not_called()
        response = get.return_value.__enter__.return_value
        response.status_code = 200
        response.headers = {"Content-Type": "image/jpeg"}
        response.iter_content.return_value = [b"photo"]
        self.assertEqual(fetch_photo(page, photo), (b"photo", "image/jpeg"))
        self.assertEqual(get.call_args.kwargs["headers"]["Referer"], page)
        self.assertFalse(get.call_args.kwargs["allow_redirects"])
        response.status_code = 302
        self.assertIsNone(fetch_photo(page, photo))
        response.status_code = 200
        response.headers["Content-Type"] = "text/html"
        self.assertIsNone(fetch_photo(page, photo))

    def test_7d_adapter_keeps_certificate_and_hostname_checks(self):
        import ssl
        from parsers.kids.pars_7d import SevenDaysAdapter

        adapter = SevenDaysAdapter()
        self.addCleanup(adapter.close)
        context = adapter.poolmanager.connection_pool_kw["ssl_context"]
        self.assertTrue(context.check_hostname)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertFalse(context.verify_flags & ssl.VERIFY_X509_PARTIAL_CHAIN)
