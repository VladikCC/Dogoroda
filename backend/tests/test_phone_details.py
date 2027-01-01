import json
from unittest import TestCase
from unittest.mock import patch, Mock

from grouping.best_offer import matches_query
from grouping.models import OfferInput
from parsers.electronics import pars_technobar as store


class PhoneDetailTest(TestCase):
    def setUp(self):
        store.phone_details.cache_clear()
        self.addCleanup(store.phone_details.cache_clear)
        store_name = 'Apple iPhone 16'
        self.row = dict(name=store_name, totalPrice=3980, id=17292, price=96, availabilityStatus='in_stock')
        self.card = ('<h1>Apple iPhone 16</h1><table><tr><th>Оперативная память</th><td>8</td></tr>'
                     '<tr><th>Память</th><td>128</td></tr><tr><th>Цвет</th><td>Розовый</td></tr></table>')

    def request(self, url, params=None, **kw):
        if params:
            data = json.dumps({'product': self.row}) if params['q'].lower() in ('iphone 16','apple iphone 16','iphone') else ''
        else:
            self.assertEqual(url,'https://technobar.by/products/17292-apple-iphone-16')
            data = self.card
        return Mock(status_code=200,content=data.encode())

    @patch('parsers.offers.save_products',side_effect=lambda rows: rows)
    def test_capacity_from_matching_page_only(self, save):
        with patch.object(store.requests,'get',side_effect=self.request):
            [row] = store.parse_technobar('iphone 16 128')
            self.assertEqual(str(row['price']),'3980')
            self.assertIn('Розовый',row['title'])
            self.assertEqual(row['facts']['attributes']['storage'],'128')
            self.assertEqual(store.parse_technobar('iphone 16 256'),[])
            self.assertEqual(store.parse_technobar('iphone 16 128 белый'),[])
            self.assertEqual(len(store.parse_technobar('iphone 16 128gb розовый')),1)

    @patch('parsers.offers.save_products',side_effect=lambda rows: rows)
    def test_wrong_card_and_stock_status(self, save):
        self.card = self.card.replace('iPhone 16','iPhone 17')
        self.row['availabilityStatus']='on_order'
        with patch.object(store.requests,'get',side_effect=self.request):
            [row] = store.parse_technobar('iphone 16')
            self.assertEqual(row['title'],'Apple iPhone 16')
            self.assertEqual(row['facts']['price_kind'],'on_order')
            self.assertEqual(store.parse_technobar('iphone 16 128'),[])
            self.row['availabilityStatus']='out_of_stock'
            self.assertEqual(store.parse_technobar('iphone 16'),[])

    def test_condition_and_multiple_finishes(self):
        for q,title in [('Roland','Roland Synthesizer B-Stock'),
                        ('iPhone','Смартфон Apple iPhone 13 128GB (звездный свет/розовый/темная ночь)'),
                        ('Samsung','Samsung Galaxy A56 8/256 Black/White')]:
            self.assertFalse(matches_query(q,OfferInput(1,title,2)))
        self.assertTrue(matches_query('Samsung',OfferInput(1,'Samsung Galaxy A56 8/256 Black',2)))
        self.assertTrue(matches_query('iphone',OfferInput(1,'Apple iPhone 15 8/256GB звездный белый',2)))
