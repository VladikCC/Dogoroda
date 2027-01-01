from unittest import TestCase
from unittest.mock import patch

from grouping.best_offer import matches_query
from grouping.models import OfferInput
from grouping.search import title_matches
from parsers.electronics.pars_texnomir import parse_texnomir


class RecoveredStores(TestCase):
    def test_consumable_maker_and_part_number(self):
        for title, yes, no in [
            ('Картридж HP 33A [CF233A]', ['HP', 'CF233A', 'HP 33A', 'HP CF233A'], ['CF233B', 'HP 33X']),
            ('Картридж HP Officejet 933XL (CN055AE)', ['HP', 'CN055AE'], ['HP 934XL']),
            ('Картридж Canon 725 (3484B002)', ['Canon', '3484B002'], ['HP', 'Canon 728']),
            ('Картридж CACTUS CS-CF453A (аналог HP CF453A)', ['картридж CACTUS'], ['HP', 'HP CF453A', 'CF453A']),
            ('Картридж для HP Laserjet 33A', ['картридж HP'], ['HP','HP 33A']),
            ('Картридж HP 33A для принтера HP LaserJet M134', ['HP 33A'], ['HP M134', 'M134']),
            ('Фильтрационная установка Bestway 58383 Картриджная (2 м³/ч)', ['Bestway'], ['картридж']),
        ]:
            for q in yes+no:
                with self.subTest(q=q,title=title):
                    self.assertEqual(title_matches(q,title), q in yes)
        row = OfferInput(1,'Картридж HP 33A [CF233A]', 23.82)
        self.assertFalse(matches_query('HP',row))
        self.assertTrue(matches_query('CF233A',row))

    @patch('parsers.offers.save_products', side_effect=lambda rows: rows)
    @patch('parsers.offers.get_json')
    def test_texnomir_search(self, get, save):
        item = dict(id=5536806,title='Телефон Apple iPhone 13 512GB (синий)',price=2130.88,stock=1,
                    productUrl='/mobile/apple/iphone13512blue',thumbnailUrl='/content/5/a.jpg')
        # The supplier uses 2 for OutOfStock and 0 for LimitedAvailability.
        get.return_value = [item,item,dict(item,stock=2,productUrl='/gone',id=6),
                            dict(item,price=0,productUrl='/zero',id=7),
                            dict(item,id=None,price=None,title='Телефоны',productUrl='/mobile')]
        rows = parse_texnomir('Apple iPhone 13')
        get.assert_called_once_with('POST', 'https://texnomir.by/search', data={'term':'Apple iPhone 13'})
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['product_url'],'https://texnomir.by/mobile/apple/iphone13512blue')
        self.assertEqual(rows[0]['img_url'],'https://texnomir.by/content/5/a.jpg')
        self.assertEqual(str(rows[0]['price']),'2130.88')
        self.assertFalse(getattr(rows,'incomplete',False))
        get.return_value = [dict(item,id=i+1,productUrl=f'/p/{i}') for i in range(50)]
        self.assertTrue(parse_texnomir('iPhone').incomplete)
        get.return_value = []
        self.assertEqual(parse_texnomir('iPhone'),[])

    @patch('parsers.offers.save_products', side_effect=lambda rows: rows)
    @patch('parsers.offers.get_json')
    def test_feed_stock_against_product_pages(self, get, save):
        from parsers.appliances.pars_tecno import parse_tecno
        get.return_value = [
            dict(id=1,title='Стиральная машина Samsung WW70AGAS22AELD',stock=0,price=1605.67,productUrl='/order'),
            dict(id=2,title='Проектор Samsung The Premiere LSP7T',stock=2,price=13297.9,productUrl='/gone'),
            dict(id=3,title='SSD Samsung 990 Pro',stock=1,price=310,productUrl='/available'),
        ]
        rows = parse_tecno('Samsung')
        self.assertEqual([r['shop_product_id'] for r in rows],['1','3'])
        self.assertEqual(rows[0]['facts']['price_kind'],'on_order')
        self.assertNotIn('price_kind',rows[1].get('facts',{}))

    def test_catalogue_brand_not_pressure_designation(self):
        from bs4 import BeautifulSoup
        from parsers.electronics.pars_kseon import SEARCH
        from parsers.core import html_search_products
        def find(q):
            markup = ''.join(f'<div class="list_item_wrapp"><div class="item-title"><a href="/{i}">{t}</a></div>'
                             f'<a href="/info/brands/{b}/">{b}</a><div class="price_matrix_wrapper">'
                             '<span class="price_value">48.16</span></div></div>'
                             for i,(b,t) in enumerate([('Fubag','Краскопульт Fubag Basic G600/1.5 HP [110103]'),
                                                      ('HP','Принтер HP LaserJet Pro M501dn')]))
            return html_search_products('kseon',SEARCH,q,BeautifulSoup(markup,'lxml'),SEARCH.url,True,10)
        self.assertEqual([r['title'] for r in find('HP')],['Принтер HP LaserJet Pro M501dn'])
        self.assertEqual(find('Краскопульт HP')[0]['facts']['brand'],'Fubag')
