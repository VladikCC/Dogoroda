import unittest
from unittest.mock import patch

from parsers import SHOP_PARSERS
from parsers.offers import woo_offers
from parsers.furniture import pars_vsedivany


class AdapterTest(unittest.TestCase):
    def test_description_must_confirm_same_model(self):
        from bs4 import BeautifulSoup
        from parsers.marketplaces.pars_shopby import description_brand
        card = BeautifulSoup('<div class="ModelList__DescBlock"><table><tr><td>'
                             'Купить Духовой шкаф Bosch Serie 6 HBG536EB4 в магазине'
                             '</td></tr></table></div>', 'lxml')
        self.assertEqual(description_brand(card, 'Духовой шкаф Serie 6 HBG536EB4'), 'bosch')
        self.assertIsNone(description_brand(card, 'Духовой шкаф Serie 6 HBG536EB5'))
        self.assertIsNone(description_brand(card, 'Духовой шкаф LG Serie 6 HBG536EB4'))

    def test_cuff_category_from_product_path(self):
        from bs4 import BeautifulSoup
        from parsers.core import html_search_products
        from parsers.medical_equipment.pars_tonometr import SEARCH
        from grouping.best_offer import matches_query
        from grouping.models import OfferInput
        q = 'манжета для тонометра'
        html = BeautifulSoup(''.join(f'<div class="row"><div class="name-actions"><div class="name">'
                                     f'<a href="/{path}/item">МАНЖЕТА АДЬЮТОР AD2240</a></div>'
                                     '<div class="price">35</div></div></div>'
                                     for path in ('tonometry/komplektuyushie-k-tonometram', 'other')), 'lxml')
        [row] = html_search_products('tonometr', SEARCH, q, html, SEARCH.url, True, 10)
        self.assertTrue(matches_query(q, OfferInput(1, row['title'], 35, facts=row['facts'])))

    def test_metadata_in_single_call(self):
        for shop, row, expected in [
            ('onliner', dict(extended_name='Nothing Phone', html_url='/phone',
                             manufacturer={'name': 'Nothing'}, schema={'name': 'Смартфоны'},
                             color_code='ffffff', description='ОЗУ 8 ГБ, память 256 ГБ',
                             prices={'price_min': {'amount': '123', 'currency': 'BYN'}}),
             {'brand': 'Nothing', 'price_kind': 'catalog_min', 'category': 'Смартфоны',
              'attributes': {'color': 'white', 'ram': '8', 'storage': '256'}}),
            ('21vek', dict(name='Nothing Phone', link='/phone', id=2, price=123, salePrice=0,
                           producerName='Nothing', categories=[{'name': 'Смартфоны'}], packSize='2'),
             {'brand': 'Nothing', 'category': 'Смартфоны', 'pack_count': '2'}),
            ('5element', dict(name='Nothing Phone', link_url='/phone', id=2, price=123,
                              brand='Nothing', attributes={'vendorcode': ['123456']}),
             {'brand': 'Nothing', 'manufacturer_code': '123456'}),
            ('mts', dict(name='Nothing Phone', link='/phone', id=2, payment={'price': 123},
                         display_specifications=[{'specification_name': 'Встроенная память (Гб)', 'value': '256'}]),
             {'attributes': {'storage': '256'}}),
        ]:
            target = {'mts': 'electronics.pars_mts', '5element': 'general_stores.pars_5element'}.get(shop, 'offers')
            with self.subTest(shop=shop), patch('requests.Session.request') as req, patch(
                    'parsers.' + target + '.save_products', side_effect=lambda rows: rows):
                payload = {'products': [row]}
                req.return_value.json.return_value = {'data': payload, 'is_success': True} if shop == 'mts' else payload
                [result] = SHOP_PARSERS[shop]('nothing', False, 10)
                req.assert_called_once()
                self.assertEqual(result['facts'], expected)
                self.assertEqual(float(result['price']), 123)
                self.assertTrue(result['product_url'].endswith('/phone'))

    @patch('parsers.offers.get_json')
    def test_used_item(self, request):
        request.return_value = [{'id': 42, 'name': 'Thinkpad', 'permalink': '/used',
                                 'prices': {'currency_code': 'BYN', 'price': '123', 'currency_minor_unit': 0},
                                 'categories': [{'name': 'Б/У ноутбуки'}]}]
        [offer] = woo_offers('https://test.by', 'Thinkpad')
        self.assertEqual(offer.facts['condition'], 'used')
        request.assert_called_once()

    @patch.object(pars_vsedivany, '_catalog_expires', 0)
    @patch.object(pars_vsedivany, '_catalog', ())
    @patch.object(pars_vsedivany, 'get_json')
    def test_price_from(self, request):
        request.return_value = [{'id': 5, 'name': 'Sofa', 'path': '/sofa',
                                 'modifications': [{'price': 60}, {'price': 44}]}]
        [offer] = pars_vsedivany.load_catalog('https://test.by')
        self.assertEqual(offer.price, 44)
        self.assertEqual(offer.facts['price_kind'], 'from')

    def test_from_price_before_cleanup(self):
        from parsers.books_and_stationery.pars_penbox import product_offer
        from parsers.books_and_stationery.pars_veryby import SEARCH
        from parsers.core import html_search_price
        from bs4 import BeautifulSoup
        card = BeautifulSoup('<div class="bumaga3"><p>Цена: от 25 BYN</p></div>', 'html.parser')
        facts = {}
        self.assertEqual(html_search_price(card, SEARCH, facts), '25')
        self.assertEqual(facts.get('price_kind'), 'from')
        with patch('requests.get') as request:
            request.return_value.content = ('<html><meta charset="utf-8"><h1>Title</h1><div class="card">'
                                            '<div class="tovar2"><strong>Цена: от 25 BYN</strong>'
                                            '<strong>Цена: 50 BYN</strong></div></div></html>').encode()
            self.assertEqual(product_offer('https://example.org').facts['price_kind'], 'from')

    def test_1k_specific_catalog_minimum(self):
        from parsers.general_stores import pars_1k
        from bs4 import BeautifulSoup
        from grouping.best_offer import matches_query
        from grouping.models import OfferInput
        soup = BeautifulSoup("""
          <div class="prod prod--toggle">
            <a class="prod__link" href="https://phone.1k.by/mobile/item.html">Nothing Phone (3a) 12/256GB</a>
            <span class="money__val" data-url-offers="/item/offers/">1 000,00 – 1 961,81</span>
          </div>""", "lxml")
        query = 'nothing phone 3a 12/256'
        with patch.object(pars_1k, 'get_soup', return_value=soup), patch.object(
                pars_1k, 'save_products', side_effect=lambda rows: rows):
            [row] = pars_1k.parse_1k(query)
            self.assertEqual(row['facts']['price_kind'], 'catalog_min')
            self.assertTrue(matches_query(query, OfferInput(1, row['title'], 1000, facts=row['facts'])))
            soup.select_one('.prod__link').string = 'Nothing Phone (3a)'
            self.assertEqual(pars_1k.parse_1k('nothing')[0]['facts']['price_kind'], 'from')

    def test_1k_other_catalog_minima(self):
        from parsers.general_stores import pars_1k
        from bs4 import BeautifulSoup
        from grouping.best_offer import matches_query
        from grouping.models import OfferInput
        for query, category, path, title in [
            ('sony wh1000xm5', 'Наушники и гарнитуры', 'digital.1k.by/audio-headphones', 'Sony WH-1000XM5'),
            ('iphone 16', 'Мобильные телефоны', 'phone.1k.by/mobile', 'Apple iPhone 16 128GB'),
            ('фен dyson', 'Фены', 'home.1k.by/individually-hairdryers', 'Dyson HD07 Supersonic'),
        ]:
            soup = BeautifulSoup(f"""
              <div class="prod prod--toggle"><a href="/wrong"></a>
                <a class="prod__link" href="https://{path}/item.html">{title}</a>
                <span class="money__val" data-url-offers="/item/offers/">768,00 – 1 250,00</span>
                <a class="prod__cat">{category}</a>
              </div>""", "lxml")
            with patch.object(pars_1k, 'get_soup', return_value=soup), patch.object(
                    pars_1k, 'save_products', side_effect=lambda rows: rows):
                [row] = pars_1k.parse_1k(query)
                self.assertEqual(row['facts']['price_kind'], 'catalog_min')
                self.assertTrue(row['product_url'].endswith('/item.html'))
                self.assertTrue(matches_query(query, OfferInput(1, row['title'], 768, facts=row['facts'])))
