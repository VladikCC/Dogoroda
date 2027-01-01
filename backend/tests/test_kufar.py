import unittest
from unittest.mock import patch

import requests

from parsers.marketplaces import pars_kufar as kufar


def ad(condition="2", **changes):
    return {
        "ad_id": condition, "subject": "iPhone 15", "type": "sell",
        "remuneration_type": "1", "price_byn": "145099",
        "images": [{"path": "adim1/a.jpg"}],
        "ad_parameters": [
            {"p": "condition", "v": condition},
            {"p": "category", "vl": "Мобильные телефоны"},
            {"p": "phones_brand", "vl": "Apple"},
            {"p": "phones_model", "vl": "iPhone 15"},
            {"p": "phablet_phones_memory", "vl": "128 ГБ"},
            {"p": "phablet_phones_sim", "vl": ["eSIM", "Nano-SIM"]},
            {"p": "region", "vl": "Минск"},
        ], **changes,
    }


@patch("parsers.offers.save_products", new=lambda rows: rows)
class KufarTest(unittest.TestCase):
    @patch.object(kufar, "get_json")
    def test_new_only(self, get):
        get.return_value = {"ads": [ad(), ad(), ad("1"), ad("0"), ad(type="buy"),
                                    ad(price_byn="0"), ad(price_byn=""), ad(remuneration_type="2")]}
        row, = kufar.parse_kufar(" iPhone 15 ")
        self.assertEqual(get.call_args.kwargs["params"]["cnd"], "2")
        self.assertEqual(row["price"], "1450.99")
        self.assertEqual(row["product_url"], "https://www.kufar.by/item/2")
        self.assertEqual(row["img_url"], "https://rms.kufar.by/v1/gallery/adim1/a.jpg")
        self.assertEqual(row["facts"], {
            "condition": "new", "brand": "Apple", "category": "Мобильные телефоны",
            "attributes": {"phones_model": "iPhone 15", "storage": "128 ГБ",
                           "phablet_phones_sim": "Nano-SIM, eSIM"},
        })

    @patch.object(kufar, "get_json")
    def test_used_is_additive(self, get):
        get.side_effect = [{"ads": [ad()]}, {"ads": [ad("1", images=[])]}]
        rows = kufar.parse_kufar("iphone 15", include_used=True)
        self.assertEqual([x["facts"]["condition"] for x in rows], ["new", "used"])
        self.assertIsNone(rows[1]["img_url"])
        self.assertEqual(get.call_args.kwargs["params"]["cnd"], "1")

    @patch.object(kufar, "get_json")
    def test_partial_failure(self, get):
        get.side_effect = [requests.Timeout(), {"ads": [ad("1")]}]
        rows = kufar.parse_kufar("iphone 15", include_used=True)
        self.assertTrue(rows.incomplete)
        self.assertEqual(len(rows), 1)

    def test_accessory_category(self):
        facts = {"category": "Аксессуары для телефонов"}
        self.assertTrue(kufar.unrelated_category("iPhone 15", facts))
        self.assertFalse(kufar.unrelated_category("чехол iPhone 15", facts))
        self.assertTrue(kufar.unrelated_category("велосипед", {"attributes": {
            "bicycles_type": "Велозапчасти"}}))
