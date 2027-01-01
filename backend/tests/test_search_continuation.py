from unittest import TestCase
from unittest.mock import patch

from grouping.best_offer import matches_query, featured_groups
from grouping.models import OfferInput
from grouping.search import title_matches
from parsers.games.pars_magicgames import parse_magicgames
from parsers.offers import Offer


class SearchContinuation(TestCase):
    def test_equivalent_forms(self):
        for query, title in [
            ('галакси s24 ультра', 'Samsung Galaxy S24 Ultra'),
            ('айфон12 мини', 'iPhone 12 mini'),
            ('краска 5 литров', 'Краска 5л'),
            ('матрас 90 на 190', 'Матрас 90х190'),
            ('манжета 18-36', 'Манжета 18–36 см'),
            ('манжета 18-36 см', 'Манжета 18 – 36 см'),
            ('usb-&gt;rs232', 'USB->RS232'),
            ('степлер до 15', 'Степлер на 15 л.'),
            ('Ручки шариковые', 'Ручка шариковая'),
            ('конструктор', 'Игровой набор с конструктором'),
            ('лампа', 'Ночник настольный'),
            ('бумага', 'Блок самоклеящийся, 200 листов'),
            ('прописи', 'Пропись для выполнения штриховки. Прописи'),
            ('Сказки Толстой Л.Н.', 'Сказка о царе — Лев Николаевич Толстой'),
            ('Сказки Пушкин А.С.', 'Сказка о рыбаке — А.С. Пушкин'),
            ('пушкин', 'Сказки Александра Пушкина'),
            ('Creality', 'Сушилка для филамента Creality SpacePi'),
            ('Punto', 'Ручки для дверей Punto Slim'),
            ('Samsung', 'Пылесос для дома Samsung VC100'),
            ('Microlife', 'Манжета Microlife 22 см'),
            ('Milwaukee', 'Аккумулятор Milwaukee 4932430483, M18'),
            ('Samsung', 'Зарядное устройство Samsung EP-T1234'),
        ]:
            with self.subTest(query=query,title=title):
                self.assertTrue(title_matches(query,title))

    def test_unrelated(self):
        for query,title in [
            ('чехол pixel 8 pro','Чехол Pixel 8 Pro XL'),
            ('штатив для камеры','Зажим для штатива камеры'),
            ('мешки для пылесоса','Пылесос без мешка'),
            ('подушка 60х60','Наволочка на подушку 60х60'),
            ('Samsung','АКБ Samsung Galaxy, Bebat'),
            ('Samsung','Коннектор Pitatel DCC.M16 Samsung'),
            ('Sony','Тросик Sony Meike S1'),
            ('Sony','EOS/Sony Nex Yongnuo с автофокусом'),
            ('Yamaha','Decksaver Yamaha Mixer'),
            ('Ariston','Регулятор температуры в водонагреватель Ariston'),
            ('Пушкин','Мемуары Иван Бобров-Пушкин'),
            ('игра','Набор. Дополнение к игре'),
            ('ручка','Ежедневник на гребне (ручка в комплекте)'),
            ('манжета 18-36','Манжета 18-38 см'),
            ('игра','Дополнение Игра престолов'),
            ('Samsung','Блок питания для ноутбука Samsung, совместимый'),
            ('Пушкин А.С. сказки','Сказка — Пушкин В.Л.'),
        ]:
            with self.subTest(query=query,title=title):
                self.assertFalse(title_matches(query,title))

    def test_game_catalog(self):
        game = Offer('Rally (PS5)', 125, '/rally', '', '34', {'category':'Игры PS5'})
        with patch('parsers.offers.get_json', return_value=[]) as http:
            parse_magicgames('игры для PS5')
            self.assertEqual(http.call_args.kwargs['params']['search'].lower(), 'ps5')
        self.assertFalse(title_matches('PS5',game.title,category='Игры PS5'))
        self.assertTrue(title_matches('игры PS5',game.title,category='Игры PS5'))
        self.assertTrue(matches_query('игры PS5',OfferInput(1,game.title,125,facts=game.facts)))
        self.assertTrue(title_matches('PS5','Консоль PS5 + Rally (PS5)'))

    def test_primary_without_configuration_or_wrong_role(self):
        for query, secondary, primary in [
            ('Acer','Системный блок Acer','Системный блок Acer Veriton X4620'),
            ('Sony','Ключ Sony ABC','Sony Alpha A6500 Body'),
            ('Nikon','Nikon UV 67mm','Объектив Nikon 50mm'),
            ('Yamaha','Yamaha Softcase Piano','Пианино Yamaha YDP-145'),
            ('Ariston','Ремкомплект Ariston 1500Вт','Водонагреватель Ariston AB11'),
            ('игра','Найди пару - игра-купоны','Настольная игра Найди пару'),
            ('PlayStation','Приставка PlayStation 5 (Game Bundle)','Приставка PlayStation 5'),
            ('книга','Книга учета 96 л.','Книга Стихи'),
            ('Звезды','Звезды: Юбилейное издание','Звезды'),
            ('котята','Котята 18+','Котята'),
            ('Диван «Гранд','Диван «Гранд Б»','Диван «Гранд»'),
            ('Степлер','Степлер ручной + скобы','Степлер ручной'),
            ('Компьютер AMD','Компьютер AMD Athlon 300GE/A520M/250W',
             'Компьютер AMD Athlon 300GE/A520M/DDR4 8GB/SSD 240GB/250W'),
            ('iphone 14','Apple iPhone 14','Apple iPhone 14 128GB'),
        ]:
            with self.subTest(query=query):
                a, b = OfferInput(1,secondary,10), OfferInput(2,primary,20)
                self.assertFalse(matches_query(query,a))
                self.assertTrue(matches_query(query,b))
                self.assertEqual(featured_groups(query,[a,b],strict_variants=True)[0].best_offer_id,2)
        for q,t in [('ключ Sony','Ключ Sony ABC'), ('книга учета','Книга учета 96 л.'),
                    ('ремкомплект Ariston','Ремкомплект Ariston 1500Вт'),
                    ('чехол pixel 8','Чехол Pixel 8')]:
            self.assertTrue(matches_query(q,OfferInput(1,t,10)),q)

    def test_verified_appliance_property(self):
        from parsers.appliances import pars_eurotechnika as store
        from unittest.mock import Mock
        def page(html):
            return Mock(status_code=200,content=html.encode(),headers={},url=store.SEARCH.url)
        def card(n):
            return f'''<div class="catalog_item"><div class="item-title"><a href="/catalog/{n}/">
                Варочная поверхность Gorenje AB{n}</a></div>
                <div class="price_matrix_wrapper"><span class="price_value">123</span></div></div>'''
        def detail(n, kind):
            return page(f'''<meta charset="utf-8"><h1>Варочная поверхность Gorenje AB{n}</h1>
              <table><tr itemprop="additionalProperty"><td itemprop="name">Тип варочной поверхности</td>
              <td itemprop="value">{kind}</td></tr></table>''')
        pages = {'1':detail(1,'индукционная'),'2':detail(2,'газовая'),'3':detail(4,'индукционная')}
        with patch('parsers.core.requests.request',return_value=page('<meta charset="utf-8">'+''.join(map(card,'123')))), \
                patch('requests.get',side_effect=lambda url,**kw: pages[url.split('/')[-2]]), \
                patch('parsers.core.save_products',side_effect=list):
            rows=store.parse_eurotechnika('Индукционная панель Gorenje')
        self.assertEqual(len(rows),1)
        self.assertIn('AB1',rows[0]['title'])
        self.assertTrue(matches_query('индукционная панель Gorenje',OfferInput(1,rows[0]['title'],123,facts=rows[0]['facts'])))

    def test_explicit_memory_roles(self):
        from grouping.attributes import build_profile
        row = build_profile(OfferInput(1,'Компьютер Ryzen 5 5600/DDR4 16GB/SSD 512GB/450W',900))
        self.assertEqual(row.fields.get('ram'),'16')
        self.assertEqual(row.fields.get('storage'),'512')
        self.assertFalse(row.conflicts)
        ambiguous = build_profile(OfferInput(2,'Компьютер DDR4 8GB/SSD 120GB/HDD 1TB',900))
        self.assertIn('memory',ambiguous.conflicts)

    def test_photo_listing(self):
        from parsers.photo_and_video import pars_sigmafoto as store
        from unittest.mock import Mock
        def product(n, desc, status):
            return f'''<div><div class="name"><a href="/{n}">Sigma ZX{n}</a></div>
                <div class="description">{desc}</div><div class="stock_status_my">Наличие:{status}</div>
                <span class="price">50 б/руб.</span><span class="price-new">40 б/руб.</span></div>'''
        html = ('<meta charset="utf-8"><div class="product-grid">'
                + product(1,'Объектив','Нет в наличии')
                + product(2,'Sigma ZX2 - аккумуляторная батарея для камеры','В наличии')
                + product(3,'Объектив','Под заказ') + product(4,'Объектив','Для Sony A') + '</div>')
        with patch.object(store.requests,'get',return_value=Mock(content=html.encode())):
            rows=list(store.sigmafoto_offers('https://sigma-foto.by','sigma'))
        self.assertEqual([o.title for o in rows],['Sigma ZX2','Sigma ZX3','Sigma ZX4'])
        self.assertEqual(rows[0].price,'40')
        self.assertEqual(rows[0].facts['catalog_role'],'accessory')
        self.assertEqual(rows[1].facts['price_kind'],'on_order')
        self.assertEqual(rows[2].facts['attributes']['mount'],'Sony A')
        self.assertTrue(matches_query('Sigma',OfferInput(4,rows[2].title,40,facts=rows[2].facts)))

    def test_multiple_woo_categories(self):
        from parsers.offers import woo_page
        categories = [{'name':'Игры PS4'}, {'name':'Скидки на PS4'}]
        [offer] = woo_page([dict(id=12,name='Racing (PS4)',permalink='/racing',
                                 prices=dict(currency_code='BYN',price='900',currency_minor_unit=2),
                                 categories=categories)],False)
        self.assertFalse(title_matches('PS4',offer.title,category=offer.facts['category']))
        self.assertTrue(title_matches('игра PS4',offer.title,category=offer.facts['category']))

    def test_edition_or_mention(self):
        for q, good, bad in [
            ('XBox','Microsoft Xbox Series X','Геймпад Wired (XBOX Series X, PC)'),
            ('Мемы','Мемы','Мемы 3. Расширение. Дополнение к игре'),
            ('Delta Pro RT','ИБП Delta Pro RT','Модуль Delta для Delta Pro RT'),
            ('Телефон iPhone 15 128GB черный','iPhone 15 128GB черный смартфон','iPhone 15 Pro 128GB черный смартфон'),
            ('Масло Valve Oil','Масло Valve Oil 50 мл','Масло Valve Spindle Oil'),
            ('Дрель Nova DR','Дрель Nova DR 32','Дрель Nova LX DR 32'),
            ('Телефон Galaxy S24 256GB черный','Телефон Galaxy S24 256GB черный',
             'Телефон Galaxy S24 256GB угольно-черный'),
            ('Game of Cats (Хиты','Game of Cats (Хиты PS4)','Game of Cats III (Хиты PS4)'),
            ('Конструктор «Радуга»','Конструктор «Радуга»','Конструктор «Город» (в ведре «Радуга»)'),
        ]:
            with self.subTest(query=q):
                self.assertTrue(title_matches(q,good))
                self.assertFalse(title_matches(q,bad))

    def test_supported_spelling(self):
        for q,t in [('cfvceyu','Телевизор Samsung'),('фззду','Apple iPhone 14'),
                    ('айфoн 14 про','Apple iPhone 14 Pro'),('самсунг а55','Samsung Galaxy A55'),
                    ('ксиаоми редми','Xiaomi Redmi Note 13'),('макита','Makita M8701B'),
                    ('пс 5 слим','Sony PlayStation 5 Slim')]:
            with self.subTest(query=q):
                self.assertTrue(title_matches(q,t))
                self.assertFalse(title_matches(q,t,False))
        self.assertFalse(title_matches('самсунг а55','Samsung A56'))

    def test_watch_reference(self):
        from parsers.jewelry_and_watches.pars_swisstime import SEARCH
        from parsers.core import html_search_products
        from bs4 import BeautifulSoup
        card = '''<div class="st-card"><a class="st-card__link" href="/catalog/tissot/pr100_t1014173305100/"></a>
            <div class="st-card__brand">Tissot</div><div class="st-card__model">PR 100</div>
            <div class="st-card__price">800 BYN</div></div>'''
        for query in ('Tissot','T1014173305100'):
            rows=html_search_products('swisstime',SEARCH,query,BeautifulSoup(card,'lxml'),SEARCH.url,True,10)
            self.assertEqual(len(rows),1)
            self.assertIn('T1014173305100',rows[0]['title'])
        prepay=card.replace('PR 100','предоплата онлайн за часы')
        self.assertFalse(html_search_products('swisstime',SEARCH,'Tissot',BeautifulSoup(prepay,'lxml'),SEARCH.url,True,10))

    def test_strict_partition_without_query(self):
        from types import SimpleNamespace
        from grouping.api import group_response, offer_revision
        rows=[SimpleNamespace(id=i,shop_name=str(i),title='LEGO 43210',price=20-i,
              product_url=f'https://test/{i}',img_url=None,facts=None) for i in range(1,4)]
        def partition(items,strict=True):
            versions={x.id:offer_revision(x) for x in items}
            return [x['offers_count'] for x in group_response(versions,items,strict_variants=strict)['groups']]
        self.assertEqual(partition(rows[:2],False),[2])
        self.assertEqual(partition(rows[:2]),[1,1])
        self.assertEqual(partition(rows),[3])
        for field in ('region','color','pack_count','condition','bundle'):
            with self.subTest(field=field):
                rows[-1].facts={field:'EU' if field=='region' else '1'}
                self.assertEqual(partition(rows),[1,1,1])
        for row in rows:
            row.facts=None
            row.title='Apple iPhone 15 128GB Black'
        self.assertEqual(partition(rows),[1,1,1])

    def test_wrong_layout_reaches_store(self):
        import main
        with patch.dict(main.SHOP_PARSERS, {'trial':lambda q,*a: observed.append(q) or []}):
            observed=[]
            main.find_stuff('cfvceyu','trial',True,10)
            main.find_stuff('cfvceyu','trial',False,0)
            self.assertEqual(observed,['samsung','cfvceyu'])

    def test_exact_model_suffix_for_leader(self):
        for suffix in ('ND','XX','EU'):
            title = 'Холодильник Atlant ХМ 4210-123 ' + suffix
            self.assertFalse(matches_query('Холодильник Atlant ХМ 4210-123',OfferInput(1,title,90)))
            self.assertTrue(matches_query(title,OfferInput(1,title,90)))

    def test_misspelled_implicit_series(self):
        self.assertTrue(title_matches('чехол Samsung galxay S23','Чехол Samsung S23'))
        self.assertFalse(title_matches('чехол Samsung galxay S23','Чехол Samsung S23 Ultra'))

    def test_accessory_by_reference_not_target_model(self):
        self.assertTrue(title_matches('DJ63-12345A','Фильтр для пылесоса DJ63-12345A/HC'))
        self.assertTrue(matches_query('DJ63-12345A',OfferInput(1,'Фильтр для пылесоса DJ63-12345A/HC',20)))
        self.assertFalse(title_matches('S24','Чехол для Samsung S24'))
        self.assertFalse(title_matches('A5000','Тачскрин для Lenovo A5000'))

    def test_brand_attested_in_feed(self):
        from parsers.offers import save_offers
        with patch('parsers.offers.save_products',side_effect=list):
            offers=[Offer('Набор для лампы Lumos',15,'/one',facts={'brand':'Lumos'}),
                    Offer('Клей для принтера Lumos',10,'/two',facts={'brand':'Delta'}),
                    Offer('Фильтр для Lumos',10,'/three')]
            rows=save_offers('test','https://test.by','Lumos',offers,True,10)
            self.assertEqual([x['product_url'] for x in rows],['https://test.by/one'])

    def test_book_author_from_matching_card_only(self):
        from parsers.general_stores import pars_oz as oz
        from unittest.mock import Mock
        product = dict(name='Детство',url='/books/more101.html',id=101,price='35')
        def page(title,author):
            return Mock(status_code=200,content=f'''<meta charset="utf-8"><h1>{title}</h1>
              <div class="b-product-title__author"><a href="/people/more42.html">{author}</a></div>
              <aside><a href="/people/more99.html">Другой писатель</a></aside>'''.encode())
        with patch.object(oz,'get_json',return_value={'products':[product]}), \
                patch('requests.get',side_effect=[page('Детство','Лев Толстой'),page('Юность','Лев Толстой')]) as get, \
                patch('parsers.offers.save_products',side_effect=list):
            self.assertFalse(oz.parse_oz('Толстой',False))
            self.assertFalse(get.called)
            [row]=oz.parse_oz('Толстой')
            self.assertEqual(row['title'],'Детство — Лев Толстой')
            product['url']='/books/more102.html'
            self.assertFalse(oz.parse_oz('Толстой'))
            product['url']='https://example.net/books/more103.html'
            self.assertFalse(oz.parse_oz('Толстой'))
            self.assertEqual(get.call_count,2)

    def test_source_words_are_not_rewritten_as_synonyms(self):
        from grouping.search import query_spelling
        self.assertEqual(query_spelling('Телефон Samsung'), 'Телефон Samsung')
        self.assertEqual(query_spelling('самсунг а55'), 'samsung a55')

    def test_stated_brand_does_not_override_product_role(self):
        from parsers.offers import save_offers
        with patch('parsers.offers.save_products',side_effect=list):
            rows=[Offer(t, 22, '/'+str(i),facts={'brand':'Samsung'})
                  for i,t in enumerate(('Аренда Samsung S23','Подарочный сертификат Samsung',
                                        'Копия Samsung Galaxy','Демонстрация Samsung на дому'))]
            self.assertFalse(save_offers('test','https://test.by','Samsung',rows,True,10))

    def test_model_and_context(self):
        for q,t in [('Omron M3','Тонометр Omron М3 Comfort'),
                    ('акустика','Аудиосистема компактная'),
                    ('полироль','Средство для полировки гитары'),
                    ('забор','Заборный блок модульный'),
                    ('Galaxy S23','Galaxy S23'),
                    ('Samsung','Galaxy S23 8 256'),
                    ('игра','Игровой набор Доктор'),
                    ('лампа','Ночник 2Вт'),
                    ('Samsung','Аксессуары к телефонам Защитная пленка Samsung для Samsung Galaxy S24'),
                    ('Milwaukee','Насадка щетка резиновая для многофункционального привода Milwaukee M18 FOPH-Y')]:
            with self.subTest(q=q,t=t):
                self.assertTrue(title_matches(q,t))
        for q,t in [('Samsung','Чехол Galaxy S23'), ('игра','Игровой компьютер'),
                    ('забор','Станция для забора воды'),('полироль','Машинка для полировки авто'),
                    ('Samsung','Galaxy S23 копия')]:
            with self.subTest(q=q,t=t):
                self.assertFalse(title_matches(q,t))

    def test_platform_accessory_is_not_console(self):
        for name in ['PS4','PS5']:
            title = 'Геймпад DualSense ('+name+')'
            self.assertFalse(title_matches(name,title,category='Аксессуары '+name))
            self.assertTrue(title_matches('геймпад '+name,title,category='Аксессуары '+name))
            self.assertTrue(title_matches(name,'Консоль '+name+' + геймпад'))
            self.assertFalse(title_matches('приставка '+name,'Приставка для зарядки ('+name+')',
                                           category='Аксессуары '+name))

    def test_company_suffix_alone_cannot_win(self):
        for suffix in ('Electronics', 'Technologies', 'Industries'):
            offer = OfferInput(1, f'Orbit {suffix} Echo', 145)
            self.assertFalse(matches_query(suffix, offer))
            self.assertTrue(matches_query(f'Orbit {suffix}', offer))
        self.assertTrue(matches_query('Ventura', OfferInput(2, 'KEF Ventura 5', 99)))

    def test_multiple_authors_not_evidence_for_specific_book(self):
        anthology = OfferInput(1, 'Поэзия природы. Избранная лирика — Иван Бунин, Сергей Есенин', 10)
        self.assertFalse(matches_query('Есенин Избранная лирика', anthology))
        self.assertTrue(matches_query('Поэзия природы', anthology))
        self.assertTrue(matches_query('Есенин Избранная лирика',
                                      OfferInput(2, 'Избранная лирика — Сергей Есенин', 15)))

    def test_single_seller_cards_alongside_catalogue_1k(self):
        from bs4 import BeautifulSoup
        from parsers.general_stores import pars_1k
        soup = BeautifulSoup("""
            <div class="prod"><a class="prod__link" href="/gift/_123/shop-81.html">Будильник Vega</a>
              <span class="money__val">78,86</span><a class="prod__cat">Интерьерные часы</a></div>
            <div class="prod"><a class="prod__link" href="/gift/_123/shop-82.html">Часы Vega</a></div>
            <div class="prod prod--toggle"><a class="prod__link" href="/gift/_123/catalog-22.html">Часы Vega 2</a>
              <span class="money__val">86,00 – 120,00</span></div>
        """, "lxml")
        with patch.object(pars_1k, 'get_soup', return_value=soup), patch.object(
                pars_1k, 'save_products', side_effect=list):
            rows = pars_1k.parse_1k('часы Vega')
        self.assertEqual([r['price'] for r in rows], ['78.86', '86.00'])
        self.assertEqual(rows[1]['facts']['price_kind'], 'from')

    def test_book_topic_cannot_win_over_original(self):
        for title in ('Звёздный путь. Факты о мире космоса',
                      'Доктор, почему Звёздный путь?'):
            self.assertFalse(matches_query('Звёздный путь', OfferInput(1, title, 9)))
        self.assertTrue(matches_query('Факты о мире', OfferInput(1, 'Факты о мире космоса', 9)))
        self.assertTrue(matches_query('Звёздный путь', OfferInput(2, 'Звёздный путь. Том 1', 18)))
        guide = 'Английский язык на примере Звёздный путь, Орбита и Пульсар'
        self.assertFalse(title_matches('Звёздный путь', guide))
        self.assertTrue(title_matches('английский язык', guide))

    def test_expansion_requested_by_subtitle(self):
        for title, query, base in [
            ('Орбита 2. Полёт к луне. Дополнение к игре', '2 Полёт к луне', 'Орбита'),
            ('Дополнение Каркассон: Башня', 'Каркассон Башня', 'Каркассон'),
            ('Манчкин 10. Искривляние времени. Дополнение к игре', '10 Искривляние времени', 'Манчкин'),
        ]:
            with self.subTest(title=title):
                self.assertTrue(title_matches(query, title))
                self.assertTrue(matches_query(query, OfferInput(1, title, 30)))
                self.assertFalse(title_matches(base, title))
                self.assertFalse(matches_query(base, OfferInput(1, title, 30)))
        self.assertFalse(title_matches('Орбита 2', 'Орбита 2. Полёт к луне. Дополнение к игре'))

    def test_explicit_compound_and_console_bundle(self):
        plaster = 'Штукатурка Мастер 2кг цемент.фасад.серая'
        self.assertTrue(title_matches('Мастер 2кг цемент.фасад', plaster))
        self.assertFalse(title_matches('цемент 2кг', plaster))
        self.assertFalse(title_matches('цемент', 'Шкаф Мастер цвет цемент'))
        bundle = 'PlayStation 5 (PS5) Slim с дисководом [2 геймпада DualSense]'
        self.assertTrue(title_matches('5 Slim PlayStation', bundle))
        self.assertFalse(matches_query('PlayStation 5 Slim', OfferInput(1, bundle, 600)))
        self.assertFalse(title_matches('PlayStation 5 Slim', 'Геймпад DualSense для PlayStation 5 Slim'))

    def test_device_type_from_product_card(self):
        from bs4 import BeautifulSoup
        from parsers.core import html_search_products
        from parsers.electronics.pars_radiomarket import SEARCH

        html = """<article class="product-miniature">
            <div class="product-category-name">Пульты LG</div>
            <div class="product-title"><a href="/425-pulty-lg/123.html">LG AKB123</a></div>
            <div class="product-price">18,00 BYN</div></article>"""
        for q in ['LG', 'пульт LG']:
            rows = html_search_products('test', SEARCH, q, BeautifulSoup(html, 'lxml'), SEARCH.url, True, 10)
            self.assertEqual(len(rows), 1)
            row = rows[0]
            offer = OfferInput(1, row['title'], 18, url=row['product_url'], facts=row['facts'])
            self.assertEqual(matches_query(q, offer), q == 'пульт LG')
        self.assertFalse(matches_query('Samsung', OfferInput(2, 'Samsung AA59', 16,
                                                           url='https://example.org/421-pulty-samsung/123')))
