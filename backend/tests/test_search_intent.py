import unittest

from grouping.search import title_matches


class IntentTest(unittest.TestCase):
    def test_device_name_before_repair_part(self):
        for query, title, expected in [
            ('samsung','Samsung Galaxy Note N5110 WIFI White, Тач скрин 8" (дигитайзер)',False),
            ('iphone','iPhone 4G Dock connector GSM Black Original',False),
            ('iphone','iPhone 4S шлейф кнопки (Power)',False),
            ('iphone','iPhone 5S задняя крышка White',False),
            ('iphone','iPhone 4S передняя камера',False),
            ('iphone','Смартфон Apple iPhone 15, передняя камера 12 Мп',True),
            ('шлейф iphone 4s','iPhone 4S шлейф кнопки (Power)',True),
            ('крышка iphone 5s','iPhone 5S задняя крышка White',True),
            ('тачскрин lenovo','Lenovo A5000. Тач скрин 7", Black',True),
            ('Lenovo A5000. Тач скрин','Lenovo A5000. Тач скрин 7", Black',True),
            ('iphone','iPhone 16 Pro 256GB Black',True),
            ('samsung','Планшет Samsung Galaxy Tab S10 с сенсорным экраном',True),
        ]:
            with self.subTest(q=query,t=title):
                self.assertEqual(title_matches(query,title),expected)

    def test_brand_of_part_not_compatible_device(self):
        from grouping.best_offer import matches_query
        from grouping.models import OfferInput
        for brand, title, result in [
            ('samsung','Картридж Samsung MLT-D203U',True),
            ('samsung','Картридж Tech аналог Samsung MLT-D203U',False),
            ('samsung','Картридж Samsung ML1610 MLT-D119S Universal (Xerox) Tech',False),
            ('samsung','Samsung Clear Case для Galaxy S26',True),
            ('samsung','Samsung Galaxy S26 Чехол для смартфона',False),
            ('canon','Бленда Canon ES-62 для Canon EF',True),
            ('canon','Аккумулятор Canon LP-E5 (аналог) для EOS',False),
            ('canon','Аккумулятор Zarrumi Canon LP-E6N',False),
            ('nikon','Аккумулятор Nikon EN-EL15 для камеры',True),
            ('nikon','Аккумулятор для Nikon EN-EL15',False),
            ('samsung','Чехол Samsung Galaxy S26 Ultra',False),
            ('samsung','Защитная пленка Samsung для Samsung Galaxy A35',True),
            ('samsung galaxy','Защитная пленка Samsung для Samsung Galaxy A35',False),
            ('конструктор','Конструктор Макси — Поле игровое (1 шт)',False),
            ('поле игровое','Конструктор Макси — Поле игровое (1 шт)',True),
        ]:
            with self.subTest(brand=brand,title=title):
                self.assertEqual(title_matches(brand,title),result)
                if result and brand!='поле игровое':
                    self.assertFalse(matches_query(brand,OfferInput(1,title,10)))

    def test_comparison_target(self):
        for q, title, result in [
            ('sony', 'Аккумулятор Sony NP-FH70 (аналог)', False),
            ('canon', 'АКБ Canon LP-E6N, аналог', False),
            ('samsung', 'Пульт Samsung BN59-01259B как оригинал', False),
            ('xiaomi', 'Xiaomi Беспроводные наушники аналог Earduds 2', False),
            ('аналог canon', 'АКБ Canon LP-E6N, аналог', True),
            ('canon', 'Аккумулятор Canon LP-E6N, аналог Sony', True),
            ('sony', 'Аккумулятор Canon LP-E6N, аналог Sony', False),
            ('аккумулятор', 'Аккумулятор Canon LP-E6N, аналог', True),
            ('sony', 'Sony камера аналоговая', True),
        ]:
            with self.subTest(q=q, title=title):
                self.assertEqual(title_matches(q, title), result)

    def test_specific_edition(self):
        for q, title, result in [
            ('iphone 16 pro', 'Apple iPhone 16 Pro Max 128GB', False),
            ('iPhone 14 Pro 256', 'iPhone 14 Pro Max 256GB', False),
            ('iphone 16 pro', 'Apple iPhone 16 Pro 128GB', True),
            ('iphone 16', 'Apple iPhone 16 Pro Max 128GB', True),
            ('iphone 16 pro max', 'Apple iPhone 16 Pro Max 128GB', True),
            ('iphone 16 pro', 'Apple iPhone 16 Pro 128GB + AirPods Max', True),
            ('чехол iphone 16 pro', 'Чехол для iPhone 16 Pro / 16 Pro Max', True),
        ]:
            with self.subTest(q=q, title=title):
                self.assertEqual(title_matches(q, title), result)

    def test_subject_or_accessory(self):
        for q,title,result in [
            ('гитара', 'Журнал-Альманах Белорусская гитара', False),
            ('журнал гитара', 'Журнал-Альманах Белорусская гитара', True),
            ('игра', 'Мир. Настольная ролевая игра. Игровое поле Деревня', False),
            ('игровое поле', 'Мир. Настольная ролевая игра. Игровое поле Деревня', True),
            ('игра', 'Игра с кубиками и игровым полем', True),
            ('ручка', 'Ежедневник А5 + ручка', False),
            ('ручка', 'Ручка шариковая + стержень', True),
            ('игра', 'Ты + Я (игра 18+ для двоих)', True),
            ('конструктор', 'Автокар + конструктор Супер-Микс', True),
            ('samsung', 'Кабель microUSB + USB Type-C Samsung EP-DG930', True),
        ]:
            with self.subTest(q=q,title=title):
                self.assertEqual(title_matches(q,title),result)
