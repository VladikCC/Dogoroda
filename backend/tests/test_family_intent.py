import unittest

from grouping.best_offer import matches_query
from grouping.models import OfferInput
from grouping.search import title_matches


class FamilyIntentTest(unittest.TestCase):
    def test_supply_category_survives_brand_and_order(self):
        from parsers.offers import woo_page
        from grouping.attributes import build_profile

        for label in ('Запасные части', 'Филаменты', 'Расходные материалы', 'Запчасти'):
            for categories in ([label, 'Bambu Lab'], ['Bambu Lab', label]):
                with self.subTest(categories=categories):
                    [row] = woo_page([{
                        'id': 42, 'permalink': '/product/a', 'name': 'Вентилятор Bambu Lab X1C',
                        'categories': [{'name': value} for value in categories],
                        'prices': {'currency_code': 'BYN', 'price': '7000', 'currency_minor_unit': 2},
                    }], False)
                    offer = OfferInput(1, row.title, row.price, facts=row.facts)
                    self.assertFalse(matches_query('Bambu', offer))
                    self.assertTrue(matches_query('Вентилятор Bambu', offer))
                    self.assertIn('catalog_role', build_profile(offer).fields)
        printer = OfferInput(1, '3D принтер Bambu Lab A1 mini', 1000, facts={'category': 'FDM/FFF'})
        self.assertTrue(matches_query('Bambu', printer))
        self.assertNotIn('catalog_role', build_profile(printer).fields)

    def test_supply_metadata(self):
        # A category explicitly identifying an accessory requires accessory
        # intent, even if a bare model is the entire listing title.
        case = OfferInput(1, 'iPhone 15', 30, facts={'category': 'Аксессуары'})
        self.assertFalse(matches_query('iPhone 15', case))
        for category in ('Creality Акссесуары', 'Филамент для 3D принтеров', 'Фотополимерная смола'):
            offer = OfferInput(1, 'Creality ABC', 30, facts={'category': category})
            self.assertFalse(matches_query('Creality', offer))
            self.assertTrue(matches_query('Creality ABC', offer))
        for path, eligible in [
            ('/music/originalnye-aksessuary-dlya-gitary/model/', False),
            ('/music/accessories/model', False),
            ('/music/synth/model?ref=accessories', True),
            ('/music/synth/model-with-accessories/', True),
        ]:
            offer = OfferInput(1, 'Roland ABC', 30, url='https://shop.invalid' + path)
            self.assertEqual(matches_query('Roland', offer), eligible)
            self.assertTrue(matches_query('Roland ABC', offer))

    def test_stand_for_other_brand(self):
        self.assertFalse(title_matches('Roland', 'Other Stand MK2 Roland Aira Comp Set'))
        self.assertTrue(title_matches('Roland', 'Roland Stand MK2'))
        self.assertTrue(title_matches('stand Roland', 'Other Stand MK2 Roland Aira Comp Set'))
        self.assertTrue(title_matches('black', 'Keyboard Stand Black'))

    def test_phone_family_evidence(self):
        self.assertTrue(matches_query('iphone', OfferInput(1, 'Смартфон iPhone16 128 ГБ', 650)))
        for title in ('Apple Смартфон , голубой', 'Смартфон Apple 13, 128 ГБ',
                      'Восстановленный Apple Смартфон SE3 2022 4/128 ГБ'):
            with self.subTest(title=title):
                self.assertTrue(title_matches('айфон', title))
                self.assertFalse(title_matches('iphone', title, fuzzy=False))
                self.assertFalse(title_matches('iphone 16', title))
                self.assertFalse(matches_query('iphone', OfferInput(1, title, 30)))
        for title in ('Чехол на смартфон Apple', 'Apple Смартфон копия', 'Смартфон Apple Watch',
                      'Смартфон Samsung с Apple Music', 'Смартфон Apple аналог', 'Apple планшет 12',
                      'Кабель для смартфона Apple', 'Смартфон Apple Green Xiaomi'):
            with self.subTest(title=title):
                self.assertFalse(title_matches('iphone', title))

    def test_known_mixed_brand_only(self):
        self.assertTrue(title_matches('samsung', 'Смартфон Sаmsung А17 8 256 ГБ', inaccuracy=0))
        self.assertTrue(title_matches('Хiаоmi', 'Xiaomi Redmi Note 13', inaccuracy=0))
        self.assertFalse(title_matches('Sаmsung', 'Чехол для Samsung A13', inaccuracy=0))
        self.assertFalse(title_matches('Sаmsung', 'Samsung A13', fuzzy=False))
        self.assertFalse(title_matches('ABC123', 'АВС123', inaccuracy=0))
        self.assertFalse(title_matches('PX7', 'PХ7', inaccuracy=0))

    def test_supplies_by_brand(self):
        for brand, title, explicit in [
            ('Yamaha', 'Yamaha School Cable 3m', 'Yamaha cable'),
            ('Roland', 'Roland Instrument Cable 1.5 m', 'Roland cable'),
            ('Bambu', 'Смазочное масло Bambu Lab для направляющих и валов', 'смазочное масло Bambu'),
            ('Cybex', 'Утепленный конверт Cybex Gold Footmuff', 'конверт Cybex'),
            ('Cybex', 'Адаптеры Cybex для автокресел 0+ на коляску', 'адаптеры Cybex'),
            ('Creality', 'Филамент Creality PLA 1 кг', 'Филамент Creality'),
            ('Bambu', 'Индукционный хотэнд Bambu H2C (правый)', 'Хотэнд Bambu'),
            ('Yamaha', 'Yamaha Genos Music Rest', 'Yamaha Music Rest'),
            ('Roland', 'Roland CK61 Bag', 'Roland Bag'),
            ('Bambu', 'Bambu Lab AMS HT — Автоматическая система подачи материала', 'Bambu AMS HT'),
            ('Creality', 'Пластиковая нить Creality CR-PLA', 'нить Creality'),
            ('Bambu', 'Камера головы BambuLab H2S Toolhead Camera', 'камера головы BambuLab'),
        ]:
            with self.subTest(title=title):
                offer = OfferInput(1, title, 40)
                self.assertFalse(matches_query(brand, offer))
                self.assertTrue(matches_query(explicit, offer))
        self.assertTrue(matches_query('Yamaha', OfferInput(2, 'Yamaha Piano + USB Cable 3m', 500)))
