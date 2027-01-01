import unittest
from unittest.mock import patch

from parsers import SHOP_PARSERS
from parsers.core import HtmlSearch, parse_html_shop


class StoreSearchTest(unittest.TestCase):
    @patch("parsers.core.save_products", side_effect=lambda fields: fields)
    @patch("parsers.core.requests.request")
    def test_prozakaz_ignores_duplicate_responsive_currency_labels(self, request, save_products):
        response = request.return_value
        response.url = "https://prozakaz.by/search?term=Samsung"
        response.headers = {"Content-Type": "text/html; charset=utf-8"}
        response.encoding = "utf-8"
        response.content = """
        <div class="product-card" data-product-id="12">
          <a href="/images/"><img src="/images/samsung.jpg"></a>
          <a class="product-card-title" href="/vacuumcleaner/samsung/vc5100">Пылесос Samsung VC5100</a>
          <div class="product-card-price">1 146,94 <span>р.</span><span>руб.</span></div>
        </div>
        """.encode()

        products = SHOP_PARSERS["prozakaz"]("Samsung", fuzzy_search=False)

        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]["price"], "1146.94")
        self.assertEqual(products[0]["img_url"], "https://prozakaz.by/images/samsung.jpg")
        save_products.assert_called_once()

    @patch("parsers.offers.save_products", side_effect=lambda fields: fields)
    @patch("parsers.general_stores.pars_oz.get_json")
    def test_oz_uses_current_offer_and_skips_phrase_suggestions(self, get_json, save_products):
        get_json.return_value = {
            "phrases": [{"text": "пушкин сказки"}],
            "products": [
                {"id": 101112102, "name": "А. С. Пушкин. Собрание сочинений",
                 "url": "/books/more101112102.html", "price": "106,93\xa0ƃ",
                 "oldPrice": "118,81\xa0ƃ"},
            ],
        }

        products = SHOP_PARSERS["oz"]("Пушкин", fuzzy_search=False)

        self.assertEqual([(p["shop_product_id"], p["price"]) for p in products],
                         [("101112102", "106.93")])
        get_json.assert_called_once_with("GET", "https://oz.by/search/suggest", params={"term": "Пушкин"})
        save_products.assert_called_once()

    @patch("parsers.offers.save_products", side_effect=lambda fields: fields)
    @patch("parsers.building_supplies.pars_svetilnik.get_json")
    def test_svetilnik_uses_stock_flag_and_minimum_variant_price(self, get_json, save_products):
        offer = {"id": 32, "title": "Люстра NewRgy", "url": "/product/newrgy",
                 "available": True, "price_min": "1238.4", "price_max": "1500",
                 "first_image": {"thumb_url": "/images/newrgy.png"}}
        get_json.return_value = [offer, {**offer, "id": 33, "url": "/product/sold-out", "available": False}]

        products = SHOP_PARSERS["svetilnik"]("NewRgy", fuzzy_search=False)

        self.assertEqual([(p["price"], p["img_url"]) for p in products],
                         [("1238.4", "https://svetilnik.by/images/newrgy.png")])
        get_json.assert_called_once_with("GET", "https://svetilnik.by/search.json",
                                         params={"page_size": 20, "lang": "ru", "q": "NewRgy"})
        save_products.assert_called_once()

    @patch("parsers.core.save_products", side_effect=lambda fields: fields)
    @patch("parsers.core.requests.request")
    def test_saves_current_price_for_distinct_matching_products(self, request, save_products):
        response = request.return_value
        response.url = "https://shop.example/search/?q=Pixel"
        response.headers = {"Content-Type": "text/html; charset=utf-8"}
        response.encoding = "utf-8"
        response.content = """
        <article class="product">
            <a class="name" href="/product/?oid=15&amp;utm_source=search">Pixel 9</a>
            <del class="old">2 099 руб.</del>
            <span class="monthly">49,99 руб.</span>
            <span class="price">1 899<sup>90</sup> руб.</span>
            <img src="data:image/gif;base64,abc" data-src="/pixel.webp">
        </article>
        <article class="product">
            <a class="name" href="/product/?oid=15">Pixel 9</a>
            <span class="price">1899.90 BYN</span>
        </article>
        <article class="product">
            <a class="name" href="/product/?oid=16">Pixel 9 Pro</a>
            <span class="price">0 BYN</span>
        </article>
        <article class="product">
            <a class="name" href="/dollar/">Pixel 9a</a>
            <span class="price">550 USD</span>
        </article>
        <article class="product">
            <a class="name" href="/monitor/">Monitor</a>
            <span class="price">150 BYN</span>
        </article>
        """.encode()
        shop = HtmlSearch(
            "https://shop.example/search/", "q", ".product", "a.name", ".price",
            split_cents=True,
        )

        products = parse_html_shop("example", shop, " Pixel ", fuzzy_search=False)

        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]["title"], "Pixel 9")
        self.assertEqual(products[0]["price"], "1899.90")
        self.assertEqual(products[0]["currency"], "BYN")
        self.assertEqual(products[0]["product_url"], "https://shop.example/product/?oid=15")
        self.assertEqual(products[0]["img_url"], "https://shop.example/pixel.webp")
        request.assert_called_once()
        self.assertEqual(request.call_args.kwargs["params"], {"q": "Pixel"})
        save_products.assert_called_once()

    @patch("parsers.offers.save_products", side_effect=lambda fields: fields)
    @patch("parsers.offers.get_json")
    def test_woocommerce_uses_the_stores_byn_minor_unit(self, get_json, save_products):
        get_json.return_value = [
            {"id": 1, "name": "Bambu &amp; Lab", "permalink": "https://3db.by/product/one/",
             "prices": {"price": "25099", "currency_code": "BYN", "currency_minor_unit": 2}},
            {"id": 2, "name": "Bambu Lab", "permalink": "https://3db.by/product/two/",
             "prices": {"price": "490", "currency_code": "BYN", "currency_minor_unit": 0}},
            {"id": 3, "name": "Bambu Lab", "permalink": "https://3db.by/product/three/",
             "prices": {"price": "30000", "currency_code": "USD", "currency_minor_unit": 2}},
        ]

        products = SHOP_PARSERS["3db"]("Bambu", fuzzy_search=False)

        self.assertEqual([(p["title"], p["price"]) for p in products],
                         [("Bambu & Lab", "250.99"), ("Bambu Lab", "490")])
        save_products.assert_called_once()
