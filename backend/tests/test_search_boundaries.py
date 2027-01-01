import unittest

from grouping.best_offer import matches_query
from grouping.models import OfferInput
from grouping.search import title_matches


class BoundaryTest(unittest.TestCase):
    def test_numeric_codes_and_subtypes(self):
        for q, yes, no in [
            ('степлер', 'Скобосшиватель DS-45L 24/6', 'Скобы для скобосшивателя'),
            ('диван', 'Тахта Эллада', 'Подлокотник для тахты'),
            ('6100', 'Противень 6100.00.0.060', 'Противень 6100.5 мм'),
            ('galaxy buds 3 pro', 'Samsung Galaxy Buds3 Pro', 'Samsung Galaxy Buds30 Pro'),
            ('кровать с под. мех.', 'Кровать с подъемным механизмом', 'Кровать с подушками'),
            ('набор ручек', 'Набор шариковых ручек', 'Ручка шариковая'),
            ('ручка', 'Набор шариковых ручек', 'Ручка-корректор'),
        ]:
            with self.subTest(q=q):
                self.assertTrue(title_matches(q, yes))
                self.assertFalse(title_matches(q, no))
        self.assertFalse(title_matches('диван', 'Тахта Эллада', False))

    def test_distinct_goods(self):
        for q, yes, no in [
            ('цемент', 'Цемент 25 кг', 'Штукатурка Бергауф Цемент'),
            ('крем', 'Крем для рук', 'Dove крем-мыло'),
            ('ламинат', 'Ламинат 8 мм', 'Подложка листовая под ламинат'),
            ('смартфон Xiaomi 18 Pro', 'Смартфон Xiaomi 18 Pro', 'Смартфон Xiaomi 18 Pro Max'),
            ('Объектив Canon RF 20mm', 'Объектив Canon RF 20mm F1.8', 'Объектив Canon RF 10-20mm F4'),
            ('Кольцо переходное M42', 'Кольцо переходное M42 на M39', 'Кольцо переходное M39 на M42'),
            ('Jura', 'Кофемашина Jura', 'Ремонт кофемашин Jura в Минске'),
            ('Sony PlayStation 5', 'Sony PlayStation 5 Slim', 'Sony PlayStation 5 DualSense White'),
            ('xbox', 'Microsoft Xbox Series X', 'FIFA 23 (Xbox One)'),
            ('playstation', 'PlayStation 5 + FIFA 23 (PS5)', 'FIFA 23 (Хиты PlayStation) [PS4]'),
            ('Canon EOS', 'Фотоаппарат Canon EOS R', 'Кольцо переходное М42 на Canon EOS'),
            ('samsung', 'Телевизор Samsung', 'Клавиатура ноутбука Samsung 300E4A'),
            ('процессор Ryzen 5 8600G', 'Процессор Ryzen 5 8600G', 'Процессор Ryzen 5 Pro 8600G'),
        ]:
            with self.subTest(q=q):
                self.assertTrue(title_matches(q, yes))
                self.assertFalse(title_matches(q, no, inaccuracy=90))
        self.assertTrue(title_matches('Игра FIFA Xbox', 'Игра FIFA 23 (Xbox One)'))
        self.assertTrue(title_matches('ремонт Jura', 'Ремонт кофемашин Jura'))
        self.assertTrue(title_matches('кольцо M42 на Canon EOS', 'Кольцо переходное M42 на Canon EOS'))

    def test_explicit_supplier(self):
        for title in ['Чехол Samsung Silicone Case Samsung Galaxy Z Fold8 (EF-EF971CWEGRU)',
                      'Ремешок Samsung Fabric Band для Galaxy Watch9', 'Samsung Book Cover Galaxy Tab A11+']:
            with self.subTest(title=title):
                self.assertTrue(title_matches('Samsung', title))
                self.assertFalse(matches_query('Samsung', OfferInput(1, title, 15)))
        self.assertFalse(title_matches('samsung', 'Чехол для Samsung A15 Silicone Case'))
        self.assertFalse(title_matches('samsung', 'Чехол Samsung A04 Silicone Case'))

    def test_secondary_is_not_best(self):
        for q, title in [
            ('PS5', 'Hollow Knight: Silksong (PS5)'),
            ('Xbox', 'Геймпад Microsoft Xbox Arctic Camo'),
            ('iPhone', 'iPhone SE 2020 64 ГБ akb 74%'),
            ('iPhone', 'Apple iPhone 15 128GB воcстановленный'),
            ('Ryzen 5 5600G', 'Компьютер AMD Ryzen 5 5600G'),
            ('диван', 'Тахта-кровать Анна'),
            ('6100', 'Противень 6100.00.0.060'),
        ]:
            with self.subTest(title=title):
                self.assertFalse(matches_query(q, OfferInput(1, title, 1)))
        self.assertTrue(matches_query('игра PS5', OfferInput(1, 'Игра FIFA (PS5)', 1)))

    def test_reverse_cases(self):
        for q, title, expected in [
            ('samsung', 'Переходник/адаптер Samsung USB Type-С - Mini Jack 3.5 mm (EE-UC10J)', True),
            ('samsung', 'Кабель Xiaomi ZMI Apple Lightning MFi AL856', False),
            ('apple', 'Кабель Xiaomi ZMI Apple Lightning MFi AL856', False),
            ('ручка', 'Стержень для автоматических ручек', False),
            ('крем', 'Крем-гель для душа', False),
            ('Штукатурка Люкс 5кг цемент.защит.', 'Штукатурка Люкс 5кг цемент.защит.отдел.', True),
            ('Lenovo A5000. Тач', 'Lenovo A5000. Тач скрин 7", Black', True),
            ('Lenovo A5000', 'Lenovo A5000. Тач скрин 7", Black', False),
            ('Замена экрана iPhone 7', 'iPhone 7+ - Замена экрана', False),
            ('Ariston', 'Циркуляционный насос посудомоечной машины Ariston / Indesit', False),
            ('Ariston', 'Тэн 1200 Вт для водонагревателей Ariston OR,UR 65103765 Оригинал', True),
            ('Ariston', 'Тэн 1200 Вт для водонагревателей Ariston', False),
            ('насос Ariston', 'Циркуляционный насос посудомоечной машины Ariston / Indesit', True),
            ('смеситель S9905T', 'Смеситель Shevanik S9905T-1', False),
            ('смеситель S9905T-1', 'Смеситель Shevanik S9905T-1', True),
            ('люлька Cot S', 'Люлька Gazelle S Cot', False),
            ('люлька Cot S', 'Люлька Cybex Cot S Lava Grey', True),
        ]:
            with self.subTest(q=q, title=title):
                self.assertEqual(title_matches(q, title), expected)

    def test_homonyms_are_not_appliance_parts(self):
        self.assertTrue(title_matches('lego','Конструктор Lego Minecraft Ледяной замок 21186'))
        self.assertTrue(title_matches('bosch','Насос Bosch EasyPump'))
        self.assertFalse(title_matches('indesit','Таймер управления Indesit/Ariston 032173'))

    def test_new_listing_boundaries(self):
        for q, title in [('xbox','Xbox Nano Controller'), ('xbox','Пополнение кошелька Xbox Live 100 Лир'),
                         ('playstation','Игровой коврик PlayStation'), ('xbox','Руль Thrustmaster T128 XBOX | PC'),
                         ('samsung','Кабель HDMI Samsung BN39-01583C'),
                         ('playstation','Светильник PlayStation 5 Icons Light PS5'),
                         ('indesit','Датчик уровня воды ДУВ Универсальный 4 контакта стиральной машины Indesit'),
                         ('canon eos','Адаптер Canon EF-EOS R'), ('бумага','Благодарность А4, бумага мелованная'),
                         ('манчкин','Легендарный Манчкин'), ('apple','Зонт RiSETIME Golf Apple Green'),
                         ('yamaha','Thomann Cover Yamaha MG06'), ('sigma','Демонстрация Sigma на дому')]:
            with self.subTest(q=q,title=title):
                self.assertFalse(matches_query(q,OfferInput(1,title,9)))
        self.assertTrue(title_matches('xbox controller','Xbox Nano Controller'))
        self.assertTrue(title_matches('манчкин','Манчкин / Munchkin'))
        self.assertTrue(title_matches('манчкин 2','Дополнение Манчкин 2. Дикий Топор'))
        self.assertFalse(title_matches('манчкин','Дополнение Манчкин 2. Дикий Топор'))
        self.assertTrue(title_matches('кабель Samsung','Кабель HDMI Samsung BN39-01583C'))
