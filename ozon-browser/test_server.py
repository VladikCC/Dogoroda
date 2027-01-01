import json
import unittest
from unittest.mock import Mock, patch

import server


def page(*skus, next_page=None):
    return {
        "widgetStates": {"tileGridDesktop": {"items": [{"sku": sku} for sku in skus]}},
        "nextPage": next_page,
    }


def collect():
    data = server.collect_pages(None, "/search/?text=nothing")
    return [tile["sku"] for tile in data["widgetStates"]["tileGridDesktop"]["items"]]


class PaginationTest(unittest.TestCase):
    @patch("server.fetch_page")
    def test_widget_then_root_cursor_and_overlapping_products(self, fetch):
        first = page(1, 2)
        first["widgetStates"]["infiniteVirtualPaginator-1"] = json.dumps({"nextPage": "/next?page=2"})
        second = page("2", 3, next_page="/next?page=3")
        second["widgetStates"]["tileGridDesktop"] = json.dumps(second["widgetStates"]["tileGridDesktop"])
        fetch.side_effect = [first, second, page(4)]
        self.assertEqual(collect(), [1, 2, 3, 4])
        self.assertEqual([call.args[1] for call in fetch.call_args_list],
                         ["/search/?text=nothing", "/next?page=2", "/next?page=3"])

    @patch("server.fetch_page")
    def test_repeated_cursor_or_repeated_results_stop_search(self, fetch):
        for second in (page(2, next_page="/two"), page(1, next_page="/three")):
            fetch.reset_mock()
            fetch.side_effect = [page(1, next_page="/two"), second]
            collect()
            self.assertEqual(fetch.call_count, 2)

    @patch("server.fetch_page")
    def test_late_failure_preserves_previous_results(self, fetch):
        fetch.side_effect = [page(1, next_page="/two"), RuntimeError("HTTP 502")]
        with self.assertLogs(level="WARNING"):
            self.assertEqual(collect(), [1])
        fetch.side_effect = RuntimeError("HTTP 403")
        with self.assertRaisesRegex(RuntimeError, "403"):
            collect()

    @patch("server.MAX_PAGES", 2)
    @patch("server.fetch_page")
    def test_page_limit(self, fetch):
        fetch.side_effect = [page(1, next_page="/two"), page(2, next_page="/three")]
        self.assertEqual(collect(), [1, 2])

    @patch("server.monotonic", side_effect=[0, 0, server.PAGE_BUDGET + 1])
    @patch("server.fetch_page", return_value=page(1, next_page="/two"))
    def test_time_limit(self, fetch, clock):
        self.assertEqual(collect(), [1])
        fetch.assert_called_once()

    def test_browser_event_before_reply(self):
        debugger = Mock()
        debugger.recv.side_effect = ['{"method":"event"}', '{"id":2,"result":{"result":{"value":true}}}']
        self.assertTrue(server.evaluate(debugger, "true", 2))
