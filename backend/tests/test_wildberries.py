import json
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import main
from parsers import SHOP_PARSERS
from parsers.catalog import shop_catalog


def product(article, name, product_price, logistics=0):
    return {"id": article, "name": name, "sizes": [
        {},
        {"price": {"basic": 275363, "product": product_price, "logistics": logistics}},
    ]}


class WildberriesTest(unittest.TestCase):
    def test_registered_as_optional_general_store(self):
        general_stores = next(category for category in shop_catalog() if category["id"] == "general_stores")
        self.assertIn({"id": "wildberries", "label": "Wildberries", "selected": False}, general_stores["shops"])

    @patch("parsers.offers.save_products", side_effect=lambda rows: rows)
    @patch("parsers.marketplaces.pars_wildberries.WildberriesConnection")
    def test_search_reads_byn_prices_and_keeps_complete_matching_cards(self, connection, save):
        query = "Кофе A&B"
        image = "https://basket-44.wbbasket.ru/vol1/part1/123/images/1.webp"
        response = connection.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = json.dumps({
            "currency": "BYN",
            "products": [
                product(123, query, 231304, 10957),
                product(123, query, 231304, 10957),
                product(124, query, 0, 100),
                product(125, query, 5000),
                product(126, "Чай", 4200),
                None,
            ],
            "images": {"123": image, "124": image, "126": image},
        }).encode()

        self.assertEqual(SHOP_PARSERS["wildberries"](f" {query} ", False), [{
            "shop_product_id": "123", "title": query, "price": "2422.61",
            "facts": {"price_kind": "with_logistics", "variant_scope": "size"},
            "product_url": "https://www.wildberries.by/catalog/123/detail.aspx",
            "img_url": image, "shop_name": "wildberries", "currency": "BYN",
        }])
        method, path = connection.return_value.request.call_args.args
        self.assertEqual((method, urlsplit(path).path), ("GET", "/search"))
        self.assertEqual(parse_qs(urlsplit(path).query), {"query": [query]})
        connection.return_value.close.assert_called_once()
        save.assert_called_once()

    @patch("parsers.offers.save_products")
    @patch("parsers.marketplaces.pars_wildberries.wildberries_page")
    def test_rejects_an_unexpected_currency(self, page, save):
        page.return_value = {"currency": "RUB", "products": [], "images": {}}
        with self.assertRaisesRegex(ValueError, "BYN"):
            SHOP_PARSERS["wildberries"]("Кофе")
        save.assert_not_called()

    @patch("parsers.marketplaces.pars_wildberries.wildberries_page")
    def test_api_calls_wildberries_only_when_selected(self, page):
        page.return_value = {"currency": "BYN", "products": [], "images": {}}
        self.assertEqual(main.find_stuff("Кофе", "", False, 10).items, [])
        page.assert_not_called()
        self.assertEqual(main.find_stuff("Кофе", "wildberries", False, 10).items, [])
        page.assert_called_once_with("Кофе")
