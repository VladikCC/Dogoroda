import json
from pathlib import Path
import unittest

from grouping.best_offer import matches_query, featured_groups
from grouping.models import OfferInput
from parsers.matching import matches_search


class SearchRelevanceTest(unittest.TestCase):
    def test_purpose_is_not_always_compatibility(self):
        for query, title, expected in [
            ('автокресло cybex', 'Автокресло Cybex Cloud Z + летний чехол', True),
            ('автокресло cybex', 'Летний чехол для автокресла Cybex Cloud Z', False),
            ('замена дисплейного модуля', 'Замена дисплейного модуля (стекла) Xiaomi', True),
            ('замена дисплейного модуля iphone', 'iPhone 6 - Замена экрана (дисплейного модуля)', True),
            ('iphone', 'iPhone 6 - Замена экрана (дисплейного модуля)', False),
            ('iphone', 'Айфон iPhone 17 Pro Max копия', False),
            ('iphone', 'Это мог бы быть айфон 100-180, PINK HOUSE', False),
            ('копия iphone', 'Айфон iPhone 17 Pro Max копия', True),
            ('iphone', 'Замена дисплейного модуля iPhone 6', False),
            ('iphone', 'Дата-кабель Lightning iPhone 11 совместимый', False),
            ('iphone', 'Переходник microUSB -> iPhone 5', False),
            ('iphone', 'Автомобильное зарядное устройство iPad, iPod, iPhone', False),
            ('кабель iphone', 'Дата-кабель Lightning iPhone 11', True),
            ('iphone 16', 'Смартфон iPhone 16 + кабель', True),
            ('замена дисплейного модуля', 'Замена стекла дисплейного модуля', False),
            ('чехол iphone 16', 'Чехол Ringke совместим с iPhone 16', True),
            ('sony', 'Аккумулятор Zarrumi аналог Sony NP-FW50', False),
            ('lego', 'Конструктор для девочек. Совместим с Лего Дупло (LEGO Duplo)', False),
            ('lego', 'Конструктор для мальчиков аналог LEGO', False),
            ('аналог lego', 'Конструктор для мальчиков аналог LEGO', True),
            ('milan', 'Стульчик для кормления с качелей VipBaby Milan', True),
            ('omron', 'Тонометр для измерения артериального давления Omron M2', True),
            ('omron', 'Манжета для измерения давления Omron', False),
            ('dexp', 'Сушилка для овощей и фруктов DEXP FD-456M', True),
            ('шампунь', 'AXE Гель для душа и шампунь 400 мл', True),
            ('шампунь', 'Дозатор для шампуня', False),
            ('ps5', 'MOUSE: P.I. For Hire (PS5)', True),
            ('iphone 16', 'Аксессуар для iPhone 15 и iPhone 16', False),
            ('iphone 16', 'Ringke Fusion для iPhone 15 и iPhone 16', False),
        ]:
            with self.subTest(title=title):
                self.assertEqual(matches_search(query, title), expected)

    def test_reviewed_store_results(self):
        fixture = Path(__file__).parent / 'fixtures/search_regressions.json'
        for q, title, expected, facts in json.loads(fixture.read_text('utf-8')):
            with self.subTest(q=q, title=title):
                extra = (facts['brand'],) if 'brand' in facts else ()
                self.assertEqual(matches_search(q, title, category=facts.get('category', ''), extra=extra), expected)
                self.assertEqual(matches_query(q, OfferInput(1, title, 10, facts=facts)), expected)

    def test_accessory_model_and_bundle_boundaries(self):
        for q, title in [
            ('чехол iphone 16', 'Чехол для iPhone 16 Pro Max (KJCR-IPH-16-PRO-MAX-SST)'),
            ('чехол samsung s24', 'Чехол для Samsung S24 Ultra / ZRS-SAM-S24-UL-MT'),
            ('манжета', 'Тонометр Microlife BP B2 Standard + манжета M'),
            ('чехол', 'Наушники AirPods with Wireless Charging Case'),
            ('apple watch', 'Apple Watch SE Protective Case'),
        ]:
            with self.subTest(q=q, title=title):
                self.assertFalse(matches_search(q, title))
                self.assertFalse(matches_query(q, OfferInput(1, title, 1)))

    def test_equivalent_forms(self):
        for q, title in [
            ('nothing phone 3a 12/256', 'Смартфон Nothing Phone (3a) 12GB/256GB белый'),
            ('nothing phone 3a 12/256', 'Nothing Phone 3А 12 ГБ + 256 ГБ'),
            ('nothing phone 3a 256 гб', 'Nothing Phone (3a) 8/256'),
            ('sony wh1000xm5', 'Наушники Sony WH-1000XM5'),
            ('холодильник атлант', 'Однокамерный холодильник ATLANT МХ-2822-80'),
            ('SSD 1 тб', 'SSD диск Apacer Panther AS350 1TB'),
            ('шины 205/55 r16', 'Зимняя шина Routeway Polargrip RY66 205/55R16 91V'),
            ('краска белая', 'Краска RAL 9003 (400мл, белый глянец)'),
            ('матрас 160x200', 'Матрас 160х200 см'), ('кабель 3х1,5', 'Кабель силовой 3х1.5-0.66'),
            ('чайник', 'Электрочайник Holt'), ('дрель', 'Дрель-шуруповерт FOSTER'),
            ('чехол iphone 16', 'Чехол-накладка G-Case Для iPhone 16 / 6601110762D'),
            ('смеситель', 'Смеситель для умывальника Wisent WP710-003'),
            ('объектив', 'Объектив Yongnuo YN50mm для Canon EF'),
            ('корм для кошек', 'Влажный корм для кошек с тунцом'),
            ('ламинат', 'Пол лам. Expert Choice Дуб Кашемир'),
            ('коврик', 'Коврик для мыши'),
            ('зубная щетка', 'Щетка зубная Oral-B'),
            ('аккумулятор', 'Аккумулятор для фотоаппарата'),
            ('чехол iphone', 'Чехол для iPhone 16 Pro'),
        ]:
            with self.subTest(q=q, title=title):
                self.assertTrue(matches_search(q, title))
                self.assertTrue(matches_query(q, OfferInput(1, title, 1)))

    def test_wrong_item_even_at_low_threshold(self):
        for q, title in [
            ('nothing phone 3a', 'Защитное стекло для Nothing Phone 3a'),
            ('nothing phone 3a', 'Ringke Fusion X для Nothing Phone (3A) Black'),
            ('nothing phone 3a 12/256', 'Nothing Phone 3 12GB/256GB'),
            ('nothing phone 3a 12/256', 'Nothing Phone 3a 8GB/256GB'),
            ('iphone 16', 'iPhone 16e'), ('iphone 16', 'Apple iPhone 15 16GB'),
            ('iphone 16', 'iPhone 16 Pro Max Silicone Case'),
            ('sony wh-1000xm5', 'Наушники Sony WH-1000XM4'),
            ('apple watch', 'Ремешок для Apple Watch 44мм'),
            ('lego 42197', 'Конструктор LEGO 42198'),
            ('объектив', 'Крышка на объектив 49MM'), ('матрас', 'Наматрасник Топпер на матрас'),
            ('стол', 'Диван Мегаполис, столик слева'), ('стол', 'Столешница'),
            ('столешница', 'Шкаф-стол рабочий 600 мм СН-114.04 + столешница'),
            ('цемент', 'Штукатурка цементная'), ('цемент', 'Готовая кухня (цвет цемент)'),
            ('тонометр', 'Манжета для тонометра'), ('кабель', 'Кабель-канал 2м'),
            ('телевизор 55', 'Телевизор iFFalcon 32S55'),
            ('пылесос dyson', 'Фильтр для пылесоса Dyson V10'),
            ('чехол iphone 16', 'Чехол для iPhone 16 Pro Max'),
            ('ssd 1 тб', 'Ноутбук Acer 1TB SSD'), ('кольцо', 'Кольцовая лампа'),
        ]:
            with self.subTest(q=q, title=title):
                self.assertFalse(matches_search(q, title, True, 40))
                self.assertFalse(matches_query(q, OfferInput(1, title, 1)))

    def test_typo_and_order(self):
        self.assertTrue(matches_search('телефно', 'Смартфон Samsung Galaxy S24'))
        self.assertFalse(matches_search('телефно', 'Чехол для телефона Samsung Galaxy S24'))
        self.assertTrue(matches_search('холодильнк атлант', 'ATLANT Холодильник ХМ 4208'))
        self.assertFalse(matches_search('холодильнк атлант', 'ATLANT Холодильник ХМ 4208', True, 0))
        self.assertFalse(matches_search('sony наушники', 'Наушники Sony', False))
        self.assertTrue(matches_search('sony наушники', 'Наушники Sony'))
        self.assertFalse(matches_search('  ! ', ''))

    def test_featured_priority(self):
        for query, cheaper, dearer in [
            ('смеситель', 'Смеситель для ванной', 'Смеситель'),
            ('матрас 160x200', 'Наматрасник на матрас 160x200', 'Матрас 160х200'),
            ('манчкин', 'Манчкин 3. Клирические ошибки (дополнение)', 'Манчкин'),
            ('каркассон', 'Мешок-счетчик: Каркассон', 'Каркассон'),
            ('iphone 16', 'Apple iPhone 16 Pro', 'Apple iPhone 16'),
        ]:
            with self.subTest(query=query):
                offers = [OfferInput(1, cheaper, 10), OfferInput(2, dearer, 20)]
                best = featured_groups(query, offers)[0]
                self.assertEqual(best.best_offer_id, 1 if query == 'смеситель' else 2)

    def test_device_or_supply(self):
        for query, title, expected in [
            ('apple watch', 'Умные часы Apple Watch SE 3 (спортивный ремешок M/L)', True),
            ('гитара', 'Акустическая гитара в комплекте с аксессуарами', True),
            ('фильтр', 'Фильтр для пылесоса Dyson', True),
            ('телевизор 43', 'Кронштейн для телевизора Baff KS 13-43', False),
            ('пылесос dreame', 'Щетка для робота пылесоса Dreame Для L10S Pro', False),
            ('объектив canon', 'Комплект крышек для объектива Zarrumi EF/EF-S для Canon', False),
            ('столешница', 'Набор комплектующих к плинтусу для столешницы', False),
            ('Чехол Samsung Galaxy S24', 'Чехол для Samsung S24', True),
            ('Чехол Samsung Galaxy S24', 'Чехол для Samsung Galaxy S24+', False),
            ('телефон', 'Чехол для телефона Pixel', False),
            ('струны для гитары', 'Струны для гитары Alice', True),
            ('корм для котят', 'Корм ProBalance Kitten', True),
            ('книга гарри поттер', 'Конструктор Centrum Гарри Поттер-Книга', False),
            ('чайник bosch', 'Чайник Mayer&Boch 1037', False),
            ('пазл 1000', 'Пазл Step Puzzle (1000эл)', True),
            ('грунтовка', 'Грунт-концентрат Ilmax 4180 5л', True),
            ('ssd 2 тб', 'SSD Kingston KC3000 2048GB', True),
            ('ssd 2 тб', 'SSD Kingston 1024GB', False),
            ('корм для собак', 'Влажный корм для кошек', False),
        ]:
            with self.subTest(query=query, title=title):
                self.assertEqual(matches_search(query, title), expected)

    def test_evidence_from_category(self):
        for q, title, category in [
            ('духовой шкаф', 'Электрический духовой шкаф GEFEST ЭДВ ДА 602 К12', 'Духовые шкафы'),
            ('струны для гитары', 'Струны для гитары Alice', 'Комплектующие, запчасти для гитар'),
            ('часы casio', 'CASIO G-SHOCK GST-B100D-1A', 'Умные часы и браслеты'),
            ('фен dyson', 'Dyson HD07 Supersonic', 'Фены'),
            ('наушники', 'Sony WH-1000XM5', 'Наушники и гарнитуры'),
        ]:
            with self.subTest(q=q):
                self.assertTrue(matches_search(q, title, category=category))
                self.assertTrue(matches_query(q, OfferInput(1, title, 1, facts={'category': category})))
        self.assertFalse(matches_query('iphone 14', OfferInput(1, r'Apple iPhone 14 Б\У Grade A 128GB', 1)))
        self.assertTrue(matches_query('ssd 1 тб', OfferInput(1, 'SSD KingSpec NE-1TB-2280 1TB', 1)))

    def test_typos_cannot_bypass_intent(self):
        for q, title, expected in [
            ('утюг', 'Утюг Bosch', True),
            ('холодиьлник', 'Холодильник Атлант', True),
            ('колонкa', 'Портативная колонка JBL', True),
            ('iphnoe 16', 'Apple iPhone 16', True),
            ('чехол iphnoe 16', 'Чехол Apple iPhone 16 Pro', False),
            ('чехло iphone 16', 'Чехол для iPhone 16', True),
            ('кукла барби', 'Барби. История одной куклы. Энциклопедия', False),
            ('цемнет', 'Кухня Модус, цемент светлый', False),
            ('столешница', 'Плинтус для столешницы', False),
            ('телевизор 43', 'LCD-панель для телевизора LG 43', False),
            ('галактика', 'Книга Галактика', True),
        ]:
            with self.subTest(q=q):
                self.assertEqual(matches_search(q, title), expected)

    def test_catalog_headphones_do_not_fragment(self):
        rows = [OfferInput(1, 'Sony WH-1000XM5 черный', 768, facts={
            'price_kind': 'catalog_min', 'category': 'Наушники и гарнитуры'}),
            OfferInput(2, 'Наушники Sony WH-1000XM5 черный', 831),
            OfferInput(3, 'Беспроводные наушники Sony WH-1000XM5 black', 855),
            OfferInput(4, 'Наушники Sony WH-1000XM5 серый', 890)]
        best = featured_groups('sony wh-1000xm5', rows)[0]
        self.assertEqual((best.best_offer_id, best.other_offer_ids), (1, [2, 3]))

    def test_snapshot_subject_and_components(self):
        for q, yes, no in [
            ('кран', 'Кран шаровой с фильтром для воды', 'Экран для ванны'),
            ('игра', 'Игра на память Лас Играс', 'Сувенир ЛАС ИГРАС'),
            ('степлер', 'Степлер №24', 'Анти степлер №24'),
            ('степлер Berlingo скобы', 'Степлер Berlingo скобы №10', 'Скоб ы для степлер ов Berlingo'),
            ('коляска', 'Коляска Bugaboo + бампер', 'Матрасик в коляску'),
            ('кукла', 'Кукла Маша + аксессуары', 'Аксессуары для куклы'),
            ('вытяжка', 'Вытяжка AKPO черное стекло', 'Вытяжка AKPO сменное стекло'),
            ('фильтр', 'Сетевой фильтр Ippon', 'Песок для фильтра бассейна'),
            ('iphone', 'Apple iPhone 15', 'Радиомикрофон (Apple iPhone)'),
            ('samsung', 'Смартфон Galaxy A17', 'Чехол для смартфона Galaxy A17'),
            ('серьги', 'Пусеты из золота', 'Золотой кулон'),
            ('бумага', 'Фотобумага 50л', 'Держатель туалетной бумаги'),
            ('гитара', 'Электрогитара Yamaha', 'Чехол для электрогитары'),
            ('замена дисплейного модуля', 'Замена стекла, дисплейного модуля', 'Замена стекла дисплейного модуля'),
            ('цемент 25', 'Цемент 25 кг', 'Цемент 50 кг'),
        ]:
            with self.subTest(q=q):
                self.assertTrue(matches_search(q, yes))
                self.assertFalse(matches_search(q, no))

    def test_snapshot_variant_evidence(self):
        for title, other in [
            ('Наушники Samsung Galaxy Buds 4 черный', 'Наушники Samsung Galaxy Buds 4 Pro черный'),
            ('Смартфон Apple iPhone 16 128GB ультрамарин', 'Смартфон Apple iPhone 16 128GB бирюзовый'),
            ('Пылесос Samsung VCC4520S36/XEV', 'Пылесос Samsung VCC4520S36/XEU'),
            ('Монитор Samsung S3 LS27D300GAIXCI', 'Монитор Samsung S3 LS24D300GAIXCI'),
            ('Планшет Samsung Tab S10 8/256 серый', 'Планшет Samsung Tab S10 6/256 серый'),
            ('Процессор AMD Ryzen 5 5600X BOX', 'Процессор AMD Ryzen 5 5600X OEM'),
        ]:
            with self.subTest(title=title):
                rows = [OfferInput(i, t, i) for i, t in enumerate([other, title, title, title], 1)]
                groups = featured_groups(title, rows)
                self.assertEqual([(g.best_offer_id, g.other_offer_ids) for g in groups if g.other_offer_ids],
                                 [(2, [3, 4])])
        for title in ['Процессор AMD Ryzen 5 5600X', 'Наушники Samsung Galaxy Buds 4',
                      'Монитор Samsung S3', 'Планшет Samsung Tab S10 256GB серый']:
            groups = featured_groups(title, [OfferInput(i, title, i) for i in range(1, 4)])
            self.assertFalse(any(g.other_offer_ids for g in groups), title)

    def test_jack_diameter_is_not_cable_length(self):
        title = 'Переходник/адаптер Samsung Mini Jack 3.5 mm (EE-UC10J), 0.09 м, белый'
        rows = [OfferInput(i, t, i) for i, t in enumerate([
            title, title.replace('Переходник/адаптер', 'Адаптер/переходник'), title,
            title.replace('3.5', '2.5'), title.replace('0.09', '0.2')], 1)]
        group = featured_groups('samsung', rows)[0]
        self.assertEqual(group.other_offer_ids, [2, 3])

    def test_headphone_model_without_category(self):
        titles = ['Sony WH-1000XM5 черный', 'Наушники Sony WH-1000XM5 черный',
                  'Беспроводные наушники Sony WH-1000XM5 BLACK', 'Sony WH-1000XM5']
        rows = [OfferInput(i, title, i) for i, title in enumerate(titles, 1)]
        self.assertEqual(featured_groups('sony wh-1000xm5', rows)[0].other_offer_ids, [2, 3])

    def test_sizes_and_category_terms(self):
        for q, title in [
            ('степлер №24', 'Степлер OfficeSpace, скоб ы №24/6'),
            ('кровать с ортопедом', 'Кровать 1,6 ортопед. Валенсия'),
            ('акустика', 'Полочная акустическая система Monitor Audio'),
            ('дуб', 'Плинтус МДФ Дуб Айсберг'),
            ('кольцо с сапфиром и бриллиантами', 'Кольцо с дорожкой из сапфиров и бриллиантов'),
            ('сказки пушкин а.с.', 'Александр Пушкин. Сказки'),
        ]:
            with self.subTest(q=q):
                self.assertTrue(matches_search(q, title))
        self.assertFalse(matches_search('степлер №24', 'Степлер №10/6'))
        self.assertFalse(matches_search('акустика', 'Стойка для акустики'))
        self.assertFalse(matches_search('кольцо с сапфиром и бриллиантами', 'Кольцо с бриллиантами'))
