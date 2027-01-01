import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import main
from parsers import SHOP_PARSERS


class ShopCatalogTest(unittest.TestCase):
    def test_catalog_lists_each_searchable_shop_once(self):
        route = next(route for route in main.app.routes if route.path == "/search/shops")
        categories = route.endpoint()
        self.assertIn("building_supplies", {category["id"] for category in categories})
        self.assertIn("jewelry_and_watches", {category["id"] for category in categories})

        shops = [shop for category in categories for shop in category["shops"]]
        self.assertCountEqual([shop["id"] for shop in shops], SHOP_PARSERS.keys())
        self.assertEqual({shop["id"] for shop in shops if shop["selected"]}, {
            "1k", "21vek", "5element", "foxstore", "mts", "onliner", "shopby",
            "silaby", "xistore",
        })

    def test_search_runs_only_the_selected_registered_parsers(self):
        product = SimpleNamespace(
            title="Товар", price=42, img_url=None,
            product_url="https://example.com/product", shop_name="oma",
        )
        selected = Mock(return_value=[product])
        other = Mock()
        with patch.dict(SHOP_PARSERS, {"oma": selected, "luch": other}, clear=True):
            result = main.find_stuff("Товар", "oma-kufar-oma-ozon", False, 15)
            empty_result = main.find_stuff("Товар", "", False, 15)

        selected.assert_called_once_with("Товар", False, 15)
        other.assert_not_called()
        self.assertEqual([item.shop for item in result.items], ["oma"])
        self.assertEqual(empty_result.items, [])

    def test_failed_shops_are_distinct_from_empty_searches(self):
        product = SimpleNamespace(id=12, title="Focal", price=416, img_url="https://audiohifi.by/photo.jpg",
                                  product_url="https://audiohifi.by/focal/", shop_name="audiohifi")
        parsers = {"musicmarket": Mock(side_effect=TimeoutError()), "ozon": Mock(return_value=[]),
                   "audiohifi": Mock(return_value=[product])}
        with patch.dict(SHOP_PARSERS, parsers, clear=True), self.assertLogs(level="ERROR"):
            result = main.find_stuff("Focal", "musicmarket-ozon-audiohifi", False, 10)
        self.assertEqual(result.failed_shops, ["musicmarket"])
        self.assertEqual(result.items[0].img_fallback, "/search/photos/audiohifi/12")
