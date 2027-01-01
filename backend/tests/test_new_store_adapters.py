import unittest
from unittest.mock import patch

from parsers import SHOP_PARSERS


class NewStoreAdaptersTest(unittest.TestCase):
    def test_price_markup_and_sale_units(self):
        from bs4 import BeautifulSoup
        from parsers.core import html_search_price
        for shop, html, price, facts in [
            ('babylux', '<li class="catalog__item-price">2185.00 руб.<span>2590.00 руб.</span></li>',
             '2185.00', {}),
            ('mi', '<div class="payment-info__price"><div class="current">от 1 099'
             '<div class="payment-info__rate-price">от 40.89 /месяц</div></div></div>',
             '1099', {'price_kind': 'from'}),
            ('santehall', '<div class="cost"><div class="price" data-currency="BYN" data-value="2311.6101">'
             '<span class="price_value">2 311.61</span></div></div>', '2311.61', {}),
            ('officemag', '<div class="price-current">91.00 р. (шт.)</div>', '91.00', {'sell_unit': 'шт'}),
            ('officemag', '<div class="price-current">14.28 р. (уп,)</div>', '14.28', {'sell_unit': 'уп'}),
        ]:
            with self.subTest(shop=shop):
                actual = {}
                config = SHOP_PARSERS[shop].args[1]
                self.assertEqual(html_search_price(BeautifulSoup(html, 'html.parser'), config, actual), price)
                self.assertEqual(actual, facts)

    @patch("parsers.electronics.pars_a1.requests.get")
    @patch("parsers.electronics.pars_a1.get_json")
    def test_a1_direct_product(self, get, product):
        import json
        from parsers.electronics.pars_a1 import A1_PRODUCT_ROUTE, search_items
        get.return_value = [['SingleFetchRedirect', 1], {'_2': 3}, 'redirect', '/catalog/p/phones/test']
        table = [{'_1': 2}, A1_PRODUCT_ROUTE, {'_3': 4}, 'data',
                 {'_5': 6, '_7': 8}, 'available', True, 'productOffer', {'_9': 10}, 'name', 'Phone']
        product.return_value.content = json.dumps(table).encode() + b'\nP11:[]'
        self.assertEqual(search_items('https://shop.a1.by', 'Phone'), [{'name': 'Phone'}])
        self.assertEqual(product.call_args.args[0], 'https://shop.a1.by/catalog/p/phones/test.data')

    @patch("parsers.electronics.pars_a1.get_json")
    def test_a1_category_redirect(self, get):
        from parsers.electronics.pars_a1 import A1_SEARCH_ROUTE, a1_offers
        redirect = [['SingleFetchRedirect', 1], {'_2': 3}, 'redirect',
                    '/catalog/s?text=Apple+iPhone&category=smartphones']
        response = [{'_1': 2}, A1_SEARCH_ROUTE, {'_3': 4}, 'data', {}]
        get.side_effect = [redirect, response]
        self.assertEqual(list(a1_offers('https://shop.a1.by', 'Apple iPhone')), [])
        self.assertEqual(get.call_args.kwargs['params'], {
            'text': 'Apple iPhone', '_routes': A1_SEARCH_ROUTE, 'category': 'smartphones'})
        get.side_effect = [redirect, redirect]
        with self.assertRaises(ValueError):
            list(a1_offers('https://shop.a1.by', 'Apple iPhone'))

    @patch("parsers.core.save_products", side_effect=lambda rows: rows)
    @patch("parsers.core.requests.request")
    def test_swisstime_uses_discounted_price_and_preserves_product_link(self, request, save_products):
        response = request.return_value
        response.url = "https://swisstime.by/search/?q=Tissot"
        response.headers = {"Content-Type": "text/html; charset=utf-8"}
        response.encoding = "utf-8"
        response.content = """
        <article class="st-card">
          <a class="st-card__link" href="/catalog/tissot/watch/">
            <img class="st-card__img" src="/watch.png">
            <div class="st-card__title">
              <div class="st-card__brand">Tissot</div>
              <div class="st-card__model">Tradition</div>
            </div>
            <div class="st-card__price st-card__price_old">1 376,00 BYN</div>
            <div class="st-card__price">1 307,20 BYN</div>
            <div class="st-card__credit">34,15 BYN /мес</div>
          </a>
        </article>""".encode()

        products = SHOP_PARSERS["swisstime"]("Tissot", fuzzy_search=False)

        self.assertEqual(
            [(p["title"], p["price"], p["product_url"]) for p in products],
            [("Tissot Tradition", "1307.20", "https://swisstime.by/catalog/tissot/watch/")],
        )

    @patch("parsers.offers.save_products", side_effect=lambda rows: rows)
    @patch("parsers.offers.get_json")
    def test_toras_uses_json_price_and_byn_minor_units(self, get_json, save_products):
        get_json.return_value = [{
            "id": 45166,
            "name": "Смеситель 1&#8260;2",
            "permalink": "https://toras.by/product/tap/",
            "prices": {"price": "12590", "currency_code": "BYN", "currency_minor_unit": 2},
            "images": [{"src": "https://toras.by/tap.jpg"}],
        }]

        products = SHOP_PARSERS["toras"]("Смеситель", fuzzy_search=False)

        self.assertEqual(
            [(p["title"], p["price"], p["shop_product_id"]) for p in products],
            [("Смеситель 1⁄2", "125.90", "45166")],
        )
        self.assertEqual(get_json.call_args.args, ("GET", "https://toras.by/wp-json/wc/store/v1/products"))
