import json
import os
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import requests

from parsers import SHOP_PARSERS
from parsers.catalog import shop_catalog


def ozon_tile(sku, title, price, image="https://cdn1.ozone.ru/photo.webp"):
    return {
        "sku": sku,
        "action": {"link": f"/product/test-{sku}/?at=tracking"},
        "tileImage": {"items": [{"image": {"link": image}}]},
        "mainState": [
            {"textDS": {"text": "Реклама"}},
            {"textDS": {"text": title, "testInfo": {"automatizationId": "tile-name"}}},
            {"priceV2": {"price": [{"textStyle": "PRICE", "text": "99,90\u2009BYN\u2009×\u200912 мес"}]}},
            {"priceV2": {"price": [
                {"textStyle": "ORIGINAL_PRICE", "text": "2 500 BYN"},
                {"textStyle": "PRICE", "text": price},
            ]}},
        ],
    }


def composer_response(status, payload):
    response = requests.Response()
    response.status_code = status
    response._content = json.dumps(payload).encode()
    return response


@patch.dict(os.environ, {"OZON_BROWSER_SOCKET": ""})
class OzonTest(unittest.TestCase):
    def test_registered_as_optional_general_store(self):
        general_stores = next(category for category in shop_catalog() if category["id"] == "general_stores")
        self.assertIn({"id": "ozon", "label": "Ozon", "selected": False}, general_stores["shops"])
        self.assertIn("ozon", SHOP_PARSERS)

    @patch("parsers.offers.save_products", side_effect=lambda rows: rows)
    @patch("requests.sessions.Session.request")
    def test_composer_search_returns_matching_complete_byn_cards(self, request, save):
        query = "Кофе A&B"
        card = ozon_tile(123, query, "1\u202f099,90 BYN")
        legacy = ozon_tile(124, query, "42 BYN")
        legacy["mainState"][1] = {"id": "name", "textAtom": {"text": query}}
        request.return_value = composer_response(200, {
            "widgetStates": {
                "tileGridDesktop-broken": "{",
                "tileGridDesktop-first": json.dumps({"items": [
                    card,
                    ozon_tile(125, query, "1000 ₽"),
                    ozon_tile(126, query, "0 BYN"),
                    ozon_tile(127, query, "10 BYN", image=""),
                    ozon_tile(128, "Чай", "10 BYN"),
                    None,
                ]}),
                "tileGrid2-second": {"items": [card, legacy]},
            },
        })

        products = SHOP_PARSERS["ozon"](query, fuzzy_search=False)

        self.assertEqual(len(products), 2)
        self.assertEqual(products[0], {
            "shop_product_id": "123", "title": query, "price": "1099.90",
            "product_url": "https://ozon.by/product/test-123/",
            "img_url": "https://cdn1.ozone.ru/photo.webp", "shop_name": "ozon",
            "currency": "BYN",
        })
        self.assertEqual(products[1]["shop_product_id"], "124")
        request.assert_called_once()
        method, url = request.call_args.args
        self.assertEqual((method.upper(), url), ("GET", "https://ozon.by/api/composer-api.bx/page/json/v2"))
        path = urlsplit(request.call_args.kwargs["params"]["url"])
        self.assertEqual((path.path, parse_qs(path.query)), ("/search/", {"text": [query]}))
        save.assert_called_once()

    @patch("parsers.offers.save_products")
    @patch("requests.sessions.Session.request")
    def test_composer_forbidden_response_fails_without_saving(self, request, save):
        response = composer_response(403, {})
        response.url = "https://ozon.by/api/composer-api.bx/page/json/v2"
        request.return_value = response
        with self.assertRaisesRegex(requests.HTTPError, "403"):
            SHOP_PARSERS["ozon"]("Кофе")
        save.assert_not_called()

    @patch.dict(os.environ, {"OZON_BROWSER_SOCKET": "/run/ozon-browser/browser.sock"})
    @patch("parsers.offers.save_products", side_effect=lambda rows: rows)
    @patch("parsers.marketplaces.pars_ozon.BrowserConnection")
    def test_composer_uses_browser_service_when_configured(self, browser_connection, save):
        response = browser_connection.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = json.dumps({
            "widgetStates": {"tileGridDesktop-live": json.dumps({
                "items": [ozon_tile(123, "Кофе", "29,95\u2009BYN")],
            })},
        }).encode()

        products = SHOP_PARSERS["ozon"]("Кофе")

        self.assertEqual([(p["price"], p["currency"]) for p in products], [("29.95", "BYN")])
        browser_connection.assert_called_once_with("/run/ozon-browser/browser.sock")
        method, path = browser_connection.return_value.request.call_args.args
        self.assertEqual((method, urlsplit(path).path), ("GET", "/search"))
        self.assertEqual(parse_qs(urlsplit(path).query), {"query": ["Кофе"]})
        browser_connection.return_value.close.assert_called_once()
        save.assert_called_once()
