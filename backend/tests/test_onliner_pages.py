import unittest
from unittest.mock import Mock, patch

import requests
from parsers.marketplaces.pars_onliner import parse_onliner


def page(current, last, *ids, total=None):
    rows = [dict(id=i, extended_name='Чехол для телефона Apple MagSafe для iPhone 16',
                 color_code='ffffff', description='накладной, цвета: ' + ('прозрачный' if i == 1 else 'белый'),
                 html_url=f'/case/{i}', prices={'price_min': {'amount': '89', 'currency': 'BYN'}})
            for i in ids]
    response = Mock()
    response.json.return_value = dict(products=rows, page=dict(current=current, last=last), total=total)
    return response


@patch('parsers.offers.save_products', side_effect=lambda rows: rows)
@patch('parsers.marketplaces.pars_onliner.requests.get')
class OnlinerPages(unittest.TestCase):
    def test_swatch_is_not_an_exact_color(self, get, save):
        get.return_value = page(1, 1, 1, 2)
        clear, white = parse_onliner('чехол iphone 16')
        self.assertEqual(clear['facts']['attributes']['color'], 'transparent')
        self.assertEqual(white['facts']['attributes']['color'], 'white')

    def test_paged(self, get, save):
        get.side_effect = [page(1, 2, 1, 2), page(2, 2, 2, 3)]
        rows = parse_onliner('чехол iphone 16')
        self.assertEqual([x['shop_product_id'] for x in rows], ['1', '2', '3'])
        self.assertEqual(get.call_args.kwargs['params']['page'], 2)
        self.assertFalse(getattr(rows, 'incomplete', False))

    def test_incomplete(self, get, save):
        for failure in (requests.Timeout(), page(1, 2, 1), page(2, 2, 1), page(2, 2)):
            get.side_effect = [page(1, 2, 1), failure]
            rows = parse_onliner('чехол iphone 16')
            self.assertEqual(len(rows), 1)
            self.assertTrue(getattr(rows, 'incomplete', False))

    def test_large_result_is_capped_by_source(self, get, save):
        get.side_effect = [page(1, 100, 1, total=9999), page(1, 2, 1, 2, total=9999),
                           page(2, 2, 3, total=9999)]
        rows = parse_onliner('чехол iphone 16')
        self.assertEqual(len(rows), 3)
        self.assertTrue(rows.incomplete)
