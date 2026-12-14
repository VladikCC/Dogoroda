import unittest
from time import time
from unittest.mock import Mock, patch

from server import CatalogClient, SearchSession


def catalog_response(status=200, products=None):
    return Mock(status_code=status, **{"json.return_value": {"products": products or []}})


class CatalogClientTest(unittest.TestCase):
    def setUp(self):
        self.client = CatalogClient()
        self.current = SearchSession("initial", "Firefox", time() + 3600)
        self.replacement = SearchSession("replacement", "Firefox", time() + 3600)

    @patch("server.get_image_routes", return_value=[(11910, 12677, "basket-44.wbbasket.ru")])
    @patch("server.request_catalog")
    @patch("server.open_search_session")
    def test_reuses_session_and_cdn_map_for_different_queries(self, open_session, request, routes):
        open_session.return_value = self.current
        request.return_value = catalog_response(
            products=[{"id": 1248939233, "pics": 11, "picsUpdate": 7}],
        )
        first = self.client.fetch("iphone 16")
        second = self.client.fetch("Кофе")
        self.assertEqual(first["currency"], "BYN")
        self.assertEqual(second["images"], {
            "1248939233": "https://basket-44.wbbasket.ru/vol12489/part1248939/1248939233/images/c516x688/1.webp?picsUpdate=7",
        })
        open_session.assert_called_once()
        routes.assert_called_once()
        self.assertEqual([call.args for call in request.call_args_list], [
            ("iphone 16", self.current),
            ("Кофе", self.current),
        ])

    @patch("server.request_catalog")
    @patch("server.open_search_session")
    def test_refreshes_rejected_cached_session_once(self, open_session, request):
        self.client.session = self.current
        open_session.return_value = self.replacement
        request.side_effect = [catalog_response(498), catalog_response()]
        self.assertEqual(self.client.fetch("Кофе")["products"], [])
        open_session.assert_called_once()
        self.assertEqual(self.client.session, self.replacement)
        self.assertEqual([call.args for call in request.call_args_list], [
            ("Кофе", self.current),
            ("Кофе", self.replacement),
        ])

    @patch("server.request_catalog", return_value=catalog_response(498))
    @patch("server.open_search_session")
    def test_rejected_new_token_is_discarded_without_retrying(self, open_session, request):
        open_session.return_value = self.current
        with self.assertRaisesRegex(RuntimeError, "498"):
            self.client.fetch("Кофе")
        open_session.assert_called_once()
        request.assert_called_once()
        self.assertIsNone(self.client.session)

    @patch("server.request_catalog", return_value=catalog_response())
    @patch("server.open_search_session")
    def test_expired_cookie_is_replaced_before_request(self, open_session, request):
        self.client.session = SearchSession("expired", "Firefox", time() - 1)
        open_session.return_value = self.replacement
        self.client.fetch("Кофе")
        open_session.assert_called_once()
        request.assert_called_once_with("Кофе", self.replacement)

    @patch("server.sleep")
    @patch("server.request_catalog")
    @patch("server.open_search_session")
    def test_retries_empty_state_envelope_with_the_same_cookie(self, open_session, request, wait):
        open_session.return_value = self.current
        envelope = Mock(status_code=200, **{"json.return_value": {"state": 0, "data": {"products": []}}})
        request.side_effect = [envelope, catalog_response(products=[{"id": 123}])]
        self.assertEqual(self.client.fetch("Кофе")["products"], [{"id": 123}])
        open_session.assert_called_once()
        self.assertEqual([call.args for call in request.call_args_list], [("Кофе", self.current)] * 2)


if __name__ == "__main__":
    unittest.main()
