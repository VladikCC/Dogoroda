from unittest import TestCase

from grouping.best_offer import matches_query
from grouping.models import OfferInput
from grouping.search import title_matches


class NaturalSearch(TestCase):
    def test_purpose_not_compatibility(self):
        for query, good, bad in [
            ('стрижка trimmer', 'Машинка для стрижки Trimmer', 'Нож для машинки Trimmer'),
            ('Salon Master', 'Машинка для стрижки Salon Master', 'Насадка для Salon Master'),
            ('6мм спорт', 'Коврик для йоги Спорт 6 мм', 'Коврик для мыши Спорт 6 мм'),
            ('8 мм йога', 'Коврик для йоги Luma 8 мм', 'Коврик для йоги Luma 6 мм'),
            ('коврик для мыши', 'Коврик для мыши Vega', 'Мышь Vega'),
        ]:
            with self.subTest(q=query):
                self.assertTrue(title_matches(query,good))
                self.assertFalse(title_matches(query,bad))

    def test_spelling_and_inflection(self):
        for q,t in [('настолка Остров','Настольная игра Остров'),
                    ('настольные игры','Настольная игра Остров'),
                    ('слуховые аппараты','Слуховой аппарат AudioLab'),
                    ('кабели 3 метра','Кабель USB 3 м'),
                    ('А2 240','Бумага для рисования A2 240 г/м²'),
                    ('папка А5','Папка офисная A5')]:
            with self.subTest(q=q):
                self.assertTrue(title_matches(q,t))
                self.assertFalse(title_matches(q,t,False))
        self.assertFalse(title_matches('А2 240','Бумага A3 240 г/м²'))
        self.assertFalse(title_matches('настолка','Настольная лампа'))

    def test_implied_unit(self):
        for q,a,b in [
            ('рюкзак 42','Рюкзак 42 л','Рюкзак 42 мл'),
            ('папка 65','Папка 65 мм','Папка 65 см'),
            ('S 96','Подгузники S 96 шт','Подгузники S 196 шт'),
            ('микшер 22XT','Микшер SOUND-22XT','Микшер SOUND-22XTS'),
            ('Canon 85','Объектив Canon 85mm','Объектив Canon 85-120mm'),
        ]:
            with self.subTest(q=q):
                self.assertTrue(title_matches(q,a))
                self.assertFalse(title_matches(q,b))
        self.assertFalse(title_matches('станок 200','Станок ZX 200 Вт'))
        self.assertFalse(title_matches('150','Масло 150мл'))
        self.assertFalse(title_matches('ABC 18','ABC 18 шт'))

    def test_cross_script(self):
        for q,t in [('кэмпинг Nord','Кэмпинг Nord'),('микрофон шур','Микрофон Shure'),
                    ('самокат скутер','Самокат Scooter'),('тонер бразер','Тонер Brother'),
                    ('сигма 18','Sigma 18'),('каска вентура','Каска Ventura'),
                    ('монитор филипс','Монитор Philips'),('гирлянда старлайт','Гирлянда Starlight')]:
            with self.subTest(q=q):
                self.assertTrue(title_matches(q,t))
        self.assertFalse(title_matches('сигма 18','Sigma 180'))
        self.assertFalse(title_matches('каска вентура','Чехол для каски Ventura'))
        self.assertFalse(title_matches('насос альфа','Насос Delta'))
        self.assertFalse(title_matches('сигма 18','Sigma 18',False))

    def test_touch_panel_needs_part_or_device_context(self):
        t='Lenovo B4000. Тач скрин 8", Black'
        self.assertTrue(title_matches('Lenovo B4000 тач',t))
        self.assertFalse(matches_query('Lenovo B4000 тач',OfferInput(1,t,45)))
        self.assertTrue(matches_query('Lenovo B4000 тач',OfferInput(2,t+' BX07123-01',45)))
        self.assertTrue(matches_query('тачскрин для планшета Lenovo B4000',
                                      OfferInput(3,t,45,facts={'category':'Тачскрин для планшета'})))

    def test_unqualified_edition(self):
        for q,t in [('Дрель Nova DR','Дрель Nova LX DR 400'),
                    ('Смартфон iPhone 15 128GB','Смартфон iPhone 15 Plus 128GB')]:
            self.assertFalse(title_matches(q,t))
            self.assertFalse(matches_query(q,OfferInput(1,t,99)))

    def test_device_part_and_ambiguous_brand(self):
        for q,t in [('фискарс P90','Пружина для секатора Fiskars P90'),
                    ('лейка для душа','Лейка для душа Omega'),('феникс','Книга Феникс')]:
            with self.subTest(q=q):
                self.assertEqual(title_matches(q,t),not q.startswith('фис'))
        self.assertTrue(title_matches('пружина Fiskars P90','Пружина для секатора Fiskars P90'))

    def test_tablet_department(self):
        from parsers.electronics.pars_nbparts import SEARCH
        from parsers.core import html_search_products
        from bs4 import BeautifulSoup
        card=BeautifulSoup('''<div class="catalog_item"><div class="item-title"><a
          href="/katalog/komplektuyushhie-dlya-planshetov-navigatorov/tachskrin-dlya-plansheta/digitizer/">Onda X456. Тач скрин 8"</a></div>
          <div class="price_matrix_wrapper"><div class="price_value">55</div></div></div>''','lxml')
        rows=html_search_products('test',SEARCH,'тачскрин для планшета',card,SEARCH.url,True,10)
        self.assertEqual(len(rows),1)
        self.assertIn('планшета',rows[0]['facts']['category'])

    def test_adapter_in_bundle(self):
        for title in ['Фотоаппарат Nikon Z7 Body + Mount Adapter FTZ', 'Камера Nikon Z7 Kit Adapter FTZ']:
            self.assertFalse(title_matches('адаптер Nikon FTZ', title))
        self.assertTrue(title_matches('адаптер Nikon FTZ','Адаптер Nikon FTZ'))
        self.assertTrue(title_matches('Nikon Z7','Камера Nikon Z7 Kit Adapter FTZ'))

    def test_normalization_equivalence(self):
        from grouping.normalize import normalize_title
        for a,b in [('1,25 кг', '1250g'), ('2,50 л', '2500ml'), ('Телефон 3А', 'смартфон 3a'),
                    ('Модель 40 Х 50','модель 40×50'), ('Optic 1 / 2', 'optic 1/2'),
                    ('аппарат 0000 Гц','аппарат 0hz'),('2″','2inch')]:
            self.assertEqual(normalize_title(a),normalize_title(b))

    def test_device_vs_monitoring_sensor(self):
        for t in ['Датчик Xiaomi Mi Temperature Monitor 2','Xiaomi Mi Humidity Monitor Pro',
                  'Xiaomi Mi Baby Monitor', 'Прибор для измерения давления Xiaomi Mi Blood Pressure Monitor']:
            with self.subTest(title=t):
                self.assertFalse(title_matches('Xiaomi Mi монитор',t))
        self.assertTrue(title_matches('монитор Xiaomi','Xiaomi Gaming Monitor 27'))
        self.assertTrue(title_matches('Xiaomi Mi Baby Monitor','Xiaomi Mi Baby Monitor'))

    def test_native_brand_hint_cannot_bypass_role(self):
        self.assertFalse(title_matches('феникс HM36','Чехол Fenix HM36'))
        self.assertFalse(title_matches('лейка D3','Крышка для Leica D3'))
        self.assertFalse(title_matches('сигма 40','Sigma 400mm'))
        self.assertFalse(title_matches('сигма 40','Sigma 40mm копия объектива'))
        self.assertFalse(title_matches('омега 32gb','Омега LX-32GB'))
        self.assertFalse(title_matches('сигма 40','Объектив Sigma 40mm копия'))
        self.assertTrue(title_matches('копия сигма 40','Объектив Sigma 40mm копия'))

    def test_equivalent_non_typo_winner(self):
        for q,t in [('гитара корт','Гитара Cort Earth 70'),
                    ('микрофон шур','Микрофон Shure SV100'),
                    ('кабель 2 метра','Кабели USB-C 2 м'),
                    ('ноутбук асус вивобук','Ноутбук Asus Vivobook 16')]:
            with self.subTest(q=q):
                self.assertTrue(matches_query(q,OfferInput(1,t,45)))
        self.assertFalse(matches_query('микрофно шур',OfferInput(1,'Микрофон Shure SV100',45)))
        self.assertFalse(title_matches('монитор Xiaomi','Xiaomi Monitor Light Bar'))
        self.assertTrue(title_matches('лампа Xiaomi','Лампа Xiaomi Monitor Light Bar'))

    def test_accessory_grade_not_device_grade(self):
        q='Смартфон Apple iPhone 15 128GB'
        t='Смартфон Apple iPhone 15 128GB + AirPods Pro'
        self.assertTrue(title_matches(q,t))
        self.assertFalse(matches_query(q,OfferInput(1,t,55)))
        self.assertFalse(title_matches(q, 'Смартфон Apple iPhone 15 Pro 128GB + наушники'))

    def test_numeric_locale(self):
        from grouping.normalize import normalize_title
        self.assertEqual(normalize_title('Объем ٢ л'),normalize_title('Объем 2 л'))

    def test_brand_suffixes_are_tokens(self):
        self.assertFalse(title_matches('планшет Nova','Чехол для планшета Nova'))
        self.assertFalse(title_matches('лейка для душа','Дальномер Leica D2'))
        self.assertFalse(title_matches('Шуруповерт A3','Шуруповерт A30'))
        self.assertFalse(title_matches('инста360 ace','Insta3600 Ace'))

    def test_branded_supplies(self):
        for q,t in [('Samsung','Щетка для пылесосов Samsung DJ54-00112D Opигинал'),
                    ('Sigma','Водонепроницаемый чехол Sigma LCP-WR5'),
                    ('Bosch','Аккумуляторы для инструмента Аккумулятор Bosch 1234A501BC'),
                    ('Makita','Адаптер Makita 1/2" для привода (4932499422)'),
                    ('Delta','Клей-карандаш Delta для печатного стола')]:
            with self.subTest(q=q):
                self.assertTrue(title_matches(q,t))
                self.assertFalse(matches_query(q,OfferInput(1,t,12)))
        for q,t in [('Samsung','Щетка для пылесосов Samsung DJ54-00112D как Opигинал'),
                    ('Sigma','Водонепроницаемый чехол для Sigma LCP-WR5'),
                    ('Bosch','Аккумулятор для инструмента Bosch 1234A501BC'),
                    ('Makita','Адаптер для Makita 1/2" (4932499422)'),
                    ('Delta','Клей-карандаш для Delta')]:
            with self.subTest(t=t):
                self.assertFalse(title_matches(q,t))

    def test_fan_merchandise_secondary(self):
        for q,t in [('Питер Пен','Альбом наклеек для фанатов Питера Пена'),
                    ('Мишка Дон','Книга для поклонников Мишки Дона')]:
            with self.subTest(q=q):
                self.assertTrue(title_matches(q,t))
                self.assertFalse(matches_query(q,OfferInput(1,t,15)))
        self.assertFalse(title_matches('Питер Пен','Справочник для фанатов Питера Петрова'))

    def test_interchangeable_heads(self):
        self.assertTrue(title_matches('Сменные насадки Orion','Насадки для зубной щетки Orion набор 3 шт'))
        self.assertFalse(title_matches('Сменные насадки Orion','Щетка Orion с насадкой'))


class PoolStore(TestCase):
    def load(self, status, schema='InStock', filter_type='Песочный', cost='1 000', q='Фильтр песочный Altura HX500', suffix=''):
        import json
        from unittest.mock import patch, Mock
        from parsers.building_supplies import pars_poolstore as store
        title = 'Фильтр Altura HX500' + suffix
        link = f'<a class="search-link" href="/hx500/">{title}</a>'
        raw = {'@type':'Product', 'name':title,'offers':{'priceCurrency':'BYN',
               'price':'1000', 'availability':'https://schema.org/'+schema}}
        detail = f'''<meta charset="utf-8"><h1>{title}</h1>
          <div class="product-info"><div class="available">{status}</div>
            <div class="product-fl-b__price"><span class="msoptionsprice-cost">{cost}</span></div></div>
          <table class="additional-attributes"><tr><th>Тип фильтра</th><td>{filter_type}</td></tr></table>
          <footer>Наличие и цену уточняйте.</footer>
          <script type="application/ld+json">{json.dumps(raw)}</script>'''
        with patch.object(store.requests,'get',side_effect=[Mock(content=x.encode()) for x in (link,detail)]), \
                patch('parsers.offers.save_products',side_effect=list):
            return store.parse_poolstore(q)

    def test_unconfirmed_price(self):
        [row]=self.load('Наличие и цену уточняйте', q='Фильтр Altura HX500')
        self.assertEqual(row['facts']['price_kind'],'check_stock')
        self.assertFalse(matches_query('Фильтр Altura HX500', OfferInput(1,row['title'],1000,facts=row['facts'])))

    def test_structured_type(self):
        [row]=self.load('В наличии')
        self.assertTrue(title_matches('Фильтр песочный Altura HX500',row['title']))
        self.assertFalse(self.load('В наличии',filter_type='Картриджный'))
        self.assertNotEqual((row.get('facts') or {}).get('price_kind'),'check_stock')

    def test_visibility_and_stock(self):
        for state,schema in [('Нет в наличии','InStock'),('','OutOfStock'),('','Discontinued')]:
            with self.subTest(state=state,schema=schema):
                self.assertFalse(self.load(state,schema,q='Фильтр Altura HX500'))
        [row]=self.load('Под заказ',q='Фильтр Altura HX500')
        self.assertEqual(row['facts']['price_kind'],'on_order')
        [row]=self.load('В наличии',cost='990',q='Фильтр Altura HX500')
        self.assertEqual(row['facts']['price_kind'],'check_stock')

    def test_filter_equipment_by_model(self):
        for title in ['Фильтр песочный Altura HX500 (20 м³/ч, 2 бар)',
                      'Фильтр Altura HX500 (20 м³/час, засыпка) — песочный']:
            self.assertTrue(title_matches('HX500',title))
            self.assertTrue(title_matches('Фильтр Altura HX500',title))
        for title in ['Фильтр для пылесоса Altura HX500',
                      'Фильтр сменный для установки Altura HX500 (20 м³/ч)',
                      'Манометр для фильтра песочного Altura HX500']:
            self.assertFalse(title_matches('HX500',title))

    def test_lookup_model_before_subtype_known(self):
        suffix = ' (20 м³/час, засыпка)'
        [row] = self.load('В наличии', q='HX500', suffix=suffix)
        self.assertIn('песочный', row['title'])
        self.assertFalse(self.load('В наличии', q='HX500', suffix=suffix, filter_type=''))


class SearchRefinement(TestCase):
    def test_derivative_and_variant(self):
        for q, title in [
            ('книга Свифт','Пересказ книги Свифт Путешествия Гулливера'),
            ('книга Толстой','Конспект книги Толстой Война и мир'),
            ('террариум','Подставка под террариум'),
            ('аквариум 90л','Тумба под аквариум 90 л'),
            ('компрессор X25','Компрессор X25 Pro'),
            ('насос NS120','Насос NS120 Max'),
            ('масло 5w30','Масло 5W-40'),
            ('объектив 24-70','Объектив 24-105mm'),
            ('объектив 24-70','Объектив 24-200mm и 70mm'),
            ('зимние 205/55','Шины зимние 205/65 R16'),
            ('OnePlus 12 256','Смартфон OnePlus Nord 4 12/256GB'),
        ]:
            with self.subTest(q=q,title=title):
                self.assertFalse(title_matches(q,title))

    def test_formats_and_word_forms(self):
        for q, title in [
            ('мы́шка Genius','Мышь Genius NX700'),
            ('зарядка 100 Вт','Зарядное устройство Baseus 100W'),
            ('для женщин куртка','Куртка женская'),
            ('зимние 205/55','Шины зимние 205/55 R16'),
            ('масло 0w20','Моторное масло 0W-20'),
            ('объектив 24-70','Объектив 24-70mm'),
            ('набор 20','Набор бит 20 шт'),
            ('RX7900XT','Видеокарта Radeon RX 7900 XT'),
            ('CM17','Клей плиточный CM 17'),
            ('насос NS120 Max','Насос NS120 Max'),
            ('принтера А4','Бумага для принтера A4'),
            ('лица Nivea','Крем для лица Nivea'),
            ('лицо Nivea','Крем для лица Nivea'),
            ('аквариум','Аквариум с тумбой 120 л'),
        ]:
            with self.subTest(q=q,title=title):
                self.assertTrue(title_matches(q,title))

    def test_partial_family_remains_searchable(self):
        self.assertTrue(title_matches('Galaxy S24','Смартфон Samsung Galaxy S24 Ultra 256GB'))
        self.assertTrue(title_matches('p44 2tb','SSD Solidigm P44 Pro 2TB'))
        self.assertTrue(title_matches('зарядное 45 Вт','Зарядное устройство 45 Вт'))

    def test_purpose_and_replacement_parts(self):
        for q,title,expected in [
            ('термос','Пробка термоса Арктика 101',False),
            ('Арктика 101','Пробка термоса Арктика 101',False),
            ('пробка термоса','Пробка термоса Арктика 101',True),
            ('X903C','Смеситель для кухни Zenta X903C',True),
            ('X903C','Картридж для смесителя Zenta X903C',False),
            ('собак 3 кг','Корм для собак Alpha 3 кг',True),
            ('лампа е14','Лампа цоколь E14',True),
            ('лампа е14','Лампа цоколь E27',False),
            ('глобус 250','Глобус физический 250 мм',True),
            ('глобус 250','Глобус физический 250 см',False),
        ]:
            with self.subTest(q=q):
                self.assertEqual(expected,title_matches(q,title))

    def test_room_name_is_not_product_name(self):
        self.assertFalse(title_matches('кухни','Смеситель для кухни Zenta X903C'))
        self.assertFalse(title_matches('кухни','Кран для кухни Zenta X903C'))
        self.assertTrue(title_matches('смеситель для кухни','Смеситель для кухни Zenta X903C'))

    def test_letter_suffix_is_not_a_typo(self):
        title = 'Ноутбук Orion LightPadX'
        self.assertFalse(title_matches('Orion LightPadS',title))
        self.assertFalse(title_matches('ноутбук lightpady',title))
        self.assertTrue(title_matches('Orion LihgtPadX',title))
        self.assertTrue(title_matches('Orion LightPadX',title))
