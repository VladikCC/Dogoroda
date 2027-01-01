import unittest
from unittest.mock import Mock, patch

import requests

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import db_config
from parsers import SHOP_PARSERS


class SearchPersistenceTest(unittest.TestCase):
    def setUp(self):
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        db_config.Base.metadata.create_all(engine)
        self.sessions = sessionmaker(bind=engine)
        patcher = patch.object(db_config, "SessionLocal", self.sessions)
        patcher.start()
        self.addCleanup(patcher.stop)

    @patch("parsers.general_stores.pars_silaby.requests.get")
    def test_sila_sale_price_without_crossed_out_amount(self, get):
        get.return_value.text = """
        <div class="tov_prew_search"><a href="/sale"><img alt="Samsung"></a>
          <div class="price"><b>1 770</b>.<b>00 <i>р</i></b><s>2 099.00 р</s></div></div>
        <div class="tov_prew_search"><a href="/zero"><img alt="Samsung"></a>
          <div class="price">0.00 р<s>120.00 р</s></div></div>"""
        self.assertEqual([r.price for r in SHOP_PARSERS['silaby']('Samsung')], [1770])

    @patch("parsers.marketplaces.pars_shopby.requests.get")
    def test_shopby_shared_destination(self, get):
        get.return_value.text = ''.join(f"""
            <div class="ModelList__DescModelBlock">
              <a class="ShopItemList__ViewProduct" data-id="{i}"
                 href="/item.php?url=https://seller.example/one">Sony WH-1000XM5 {color}</a>
              <div class="PriceBlock__PriceFirst"><span>900</span></div>
            </div>""" for i, color in enumerate(('черный', 'серый', 'розовый')))
        rows = SHOP_PARSERS['shopby']('sony')
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(r.facts['variant_scope'] == 'multiple' for r in rows))
        self.assertEqual(len(SHOP_PARSERS['shopby']('sony черный')), 1)

    def test_batch_upserts_same_urls_and_returns_search_order(self):
        first = {
            "shop_product_id": "1",
            "title": "Phone",
            "price": "1 200,50",
            "product_url": "https://shop.example/phone",
            "shop_name": "example",
        }
        second = {
            **first, "shop_product_id": "2", "title": "Phone Pro",
            "product_url": "https://shop.example/pro",
        }
        initial = db_config.save_products([first, second])
        updated = db_config.save_products([second, {**first, "price": 1190}])

        self.assertEqual([p.id for p in updated], [initial[1].id, initial[0].id])
        self.assertEqual([p.price for p in updated], [1200.5, 1190])
        with self.sessions() as session:
            self.assertEqual(session.query(db_config.Product).count(), 2)

    @patch("parsers.marketplaces.pars_onliner.requests.get")
    def test_onliner_uses_minimum_byn_price_from_catalog_json(self, get):
        product = {
            "id": 41,
            "extended_name": "Apple iPhone 15 128GB",
            "html_url": "https://catalog.onliner.by/mobile/apple/iphone15",
            "images": {"header": "//content.onliner.by/image.png"},
            "prices": {"price_min": {"amount": "2414.00", "currency": "BYN"}},
        }
        get.return_value.text = ""
        get.return_value.json.return_value = {"products": [
            product,
            {**product, "id": 42, "html_url": "/no-price", "prices": None},
            {**product, "id": 43, "extended_name": "Wireless headphones"},
        ]}

        products = SHOP_PARSERS["onliner"]("  iPhone  ", False)

        self.assertEqual(get.call_args.args[0],
                         "https://catalog.onliner.by/sdapi/catalog.api/search/products")
        self.assertEqual(get.call_args.kwargs["params"], {"query": "iPhone"})
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0].price, 2414.0)
        self.assertEqual(products[0].product_url, product["html_url"])
        self.assertEqual(products[0].img_url, "https://content.onliner.by/image.png")

    @patch("parsers.general_stores.pars_21vek.requests.post")
    def test_21vek_uses_regular_price_when_sale_is_zero(self, post):
        post.return_value.json.return_value = {"products": [{
            "id": 41,
            "name": "Apple iPhone 15",
            "salePrice": "0,00",
            "price": "2414.00",
            "link": "/mobile/apple/iphone15.html",
        }]}

        products = SHOP_PARSERS["21vek"]("iPhone", False)

        self.assertEqual([product.price for product in products], [2414.0])

    def test_nextjs_uses_json_and_refreshes_stale_build(self):
        from parsers.nextjs import NextSearch

        base = "https://shop.example"
        search = NextSearch(base)
        html_one = b"""<html><script id="__NEXT_DATA__" type="application/json">
        {"buildId":"old","props":{"pageProps":{"results":[1]}}}
        </script></html>"""
        html_two = html_one.replace(b'"old"', b'"new"').replace(b"[1]", b"[3]")
        session = Mock()
        session.get.side_effect = [
            self.response(html_one),
            self.response(b'{"pageProps":{"results":[2]}}'),
            self.response(b"", 404),
            self.response(html_two),
            self.response(b'{"pageProps":{"results":[4]}}'),
        ]

        for number in range(1, 5):
            self.assertEqual(search.page_props("/search/", session.get, params={"q": "Pixel"}),
                             {"results": [number]})

        self.assertEqual([call.args[0] for call in session.get.call_args_list], [
            base + "/search/", base + "/_next/data/old/search.json",
            base + "/_next/data/old/search.json", base + "/search/",
            base + "/_next/data/new/search.json",
        ])

    @staticmethod
    def response(content, status=200):
        response = requests.Response()
        response.status_code = status
        response._content = content
        return response
