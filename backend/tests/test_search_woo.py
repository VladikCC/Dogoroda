import json
from unittest import TestCase
from unittest.mock import patch
import requests
from parsers.offers import parse_offer_feed, woo_offers
from grouping.best_offer import matches_query
from grouping.models import OfferInput


def page(items, pages=2):
    response = requests.Response()
    response.status_code = 200
    response.headers['X-WP-TotalPages'] = str(pages)
    response._content = json.dumps([
        {'id':i,'name':'iPhone 16', 'permalink':f'https://example.org/item/{i}',
         'prices':{'price':'123450','currency_code':'BYN','currency_minor_unit':2},
         'is_in_stock':i!=2, 'is_on_backorder':i==3,
         'categories':[{'name':'16 series (обмен)'}] if i==4 else []}
        for i in items]).encode()
    return response


class WooTest(TestCase):
    def search(self,*responses):
        with patch('parsers.offers.requests.request',side_effect=responses) as http, \
                patch('parsers.offers.save_products',side_effect=list):
            rows=parse_offer_feed('sample','https://example.org',woo_offers,'iphone')
        self.http=http
        return rows

    def test_follow_pages_and_stock(self):
        rows=self.search(page([1,2]),page([1,3,4]))
        self.assertEqual([x['shop_product_id'] for x in rows],['1','3','4'])
        self.assertEqual(self.http.call_args.kwargs['params']['page'],2)
        self.assertFalse(getattr(rows,'incomplete',False))
        self.assertEqual(rows[1]['facts']['price_kind'],'on_order')
        self.assertEqual(rows[2]['facts']['condition'],'exchange')
        for row in rows[1:]:
            self.assertFalse(matches_query('iphone', OfferInput(1,row['title'],row['price'],facts=row['facts'])))

    def test_partial_and_repeated_pages(self):
        for later in (requests.Timeout(),page([]),page([1]),page([1],99)):
            with self.subTest(later=later):
                rows=self.search(page([1],3),later)
                self.assertEqual(len(rows),1)
                self.assertTrue(getattr(rows,'incomplete',False))
                self.assertEqual(self.http.call_count,2)
        with self.assertRaises(requests.Timeout):
            self.search(requests.Timeout())

    def test_trade_in_price_not_a_cash_offer(self):
        self.assertFalse(matches_query('iphone',OfferInput(1,'(новый. обмен.) Apple iPhone 16 128GB',1250)))
        self.assertTrue(matches_query('iphone',OfferInput(1,'Apple iPhone 16 128GB',1250)))
