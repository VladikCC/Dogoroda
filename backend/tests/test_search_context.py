from unittest import TestCase
from grouping.search import title_matches
from grouping.best_offer import matches_query
from grouping.models import OfferInput


class ContextTest(TestCase):
    def test_brand_relation(self):
        for q, title, want in [
            ('samsung','Барабан Samsung ML2250, Xerox Phaser 3150',False),
            ('samsung','Вал заряда к Samsung ML1210',False),
            ('вал заряда','Вал заряда к Samsung ML1210',True),
            ('bosch','Камера сливного насоса стиральных машин Bosch',False),
            ('Ariston','Тэн в духовой шкаф Ariston 2250вт',False),
            ('Ariston','Духовой шкаф Ariston',True),
            ('samsung','Тонер Samsung 1кг универсальный',False),
            ('samsung','Картриджи для принтеров и МФУ Картридж Samsung MLT-D203U',True),
            ('samsung','Картридж для принтера Samsung MLT-D203U',False),
            ('samsung','Чехол для телефона Samsung Slim Magnet Case для Samsung Galaxy S26',True),
            ('samsung','Чехол для телефона Samsung Galaxy S26',False),
            ('Canon','Адаптер крепления Canon EF-EOS R',True),
            ('Canon EOS','Фотоаппарат Canon EOS R10 Body + адаптер крепления EF-EOS R',True),
            ('Canon EOS','Адаптер Canon EF-EOS R',False),
            ('адаптер Canon EOS','Адаптер Canon EF-EOS R',True),
            ('sony','Адаптер M42 - Sony NEX',False),
            ('Sony','Объектив Samyang 35mm Sony E',False),
            ('Sony','Объектив Sony FE 35mm F1.8',True),
            ('Sony Alpha','Фотоаппарат Sony A7C Body Black',True),
            ('Sony Alpha','Фотоаппарат Sony DSC-RX100',False),
            ('Cybex','Коляска для двойни Cybex Gazelle S',True),
            ('Bosch','Шкаф для подогрева посуды Bosch BIC630NS1',True),
            ('Samsung','Кабель для Samsung Galaxy',False),
            ('Sony','Кабель питания Sony ZV-1',True),
        ]:
            with self.subTest(q=q,title=title):
                self.assertEqual(title_matches(q,title),want)

    def test_generic_and_specific(self):
        for q,title,want in [
            ('кабель','Межблочный аудиокабель RCA',True),
            ('кабель','Шнур оптический (патч-корд) SC/APC',True),
            ('плитка','Экоплитка Травница',True),
            ('плитка','Плитка керамическая',True),
            ('стол','Детский игровой столик',True),
            ('ручка','Корректор- ручка 7 мл',False),
            ('ручка','Подарочный ежедневник + ручка',False),
            ('бумага','Бланк А4 Почетная грамота, бумага мелованная',False),
            ('гитара','Нотный учебный сборник. Гитара по нотам',False),
            ('пазл','Коврик-пазл массажный модульный',False),
            ('коврик пазл','Коврик-пазл массажный модульный',True),
            ('6100','Крышка горелки SAN6100.00.0.076',True),
            ('6100','Стекло внутреннее 6100.19.0.003-01',True),
            ('6100','Стекло для смартфона 6100',False),
            ('6100','Стекло 16100.50.0',False),
            ('стол','Столешница',False),
            ('стол','Пеленальный комод Indigo Style (узкий столик)',False),
            ('стол','Набор для купания, ванночка и пеленальный столик',False),
        ]:
            with self.subTest(q=q,title=title):
                self.assertEqual(title_matches(q,title),want)
        self.assertFalse(matches_query('6100',OfferInput(1,'Стекло внутреннее 6100.19.0.003-01',5)))
        self.assertFalse(title_matches('стол','Столик',False))

    def test_strict_primary(self):
        for query, secondary, direct in [
            ('Sony','Тросик Sony Meike S1','Фотоаппарат Sony Alpha'),
            ('PlayStation','PlayStation Portal Remote Player','PlayStation 5'),
            ('PlayStation 5 Slim','PlayStation 5 Slim Digital Edition','PlayStation 5 Slim'),
            ('Canon EOS','Фотоаппарат Canon EOS R10 Kit 18-55mm','Фотоаппарат Canon EOS R10 Body'),
            ('Nintendo','Прошитый Nintendo Switch Lite + игры','Nintendo Switch Lite'),
            ('Bosch','Щетки стеклоочистителя Bosch 3397005158','Холодильник Bosch KGN39'),
            ('Cybex','Дождевик Cybex Beezy','Коляска Cybex Beezy'),
            ('Xiaomi','Прокладка фланцевая Xiaomi','Кофеварка Xiaomi'),
            ('Bambu','Смазка Bambu Lab для ходовых винтов','3D принтер Bambu Lab P3C'),
            ('3D принтер Bambu Lab P3C','3D принтер Bambu Lab P3C Combo','3D принтер Bambu Lab P3C'),
            ('бумага','Туалетная бумага на втулке','Бумага А4'),
            ('конструктор Макси','Детский конструктор Строитель в ведре «Макси»','Конструктор Макси'),
            ('IPPON Innova RTB','Модуль Ippon SNMP для Ippon Innova RTB','ИБП Ippon Innova RTB 1000'),
            ('материнская плата Asus Prime B650M-A','Материнская плата Asus Prime B650M-A II-CSM',
             'Материнская плата Asus Prime B650M-A'),
        ]:
            with self.subTest(q=query,title=secondary):
                self.assertFalse(matches_query(query,OfferInput(1,secondary,10)))
                self.assertTrue(matches_query(query,OfferInput(2,direct,20)))
                self.assertTrue(matches_query(secondary,OfferInput(1,secondary,10)))

    def test_broad_query_can_feature_any_edition(self):
        for q,title in [('playstation','PlayStation 5 Slim Digital Edition'),
                        ('canon','Фотоаппарат Canon EOS R10 Kit 18-55mm'),
                        ('Bambu','3D принтер Bambu Lab P3C Combo'),
                        ('Материнская плата Asus','Материнская плата Asus Prime B650M-A II-CSM'),
                        ('Конструктор «Город-1»','Конструктор «Город-1» в ведре')]:
            with self.subTest(q=q):
                self.assertTrue(matches_query(q,OfferInput(1,title,10)))
