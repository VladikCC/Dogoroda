import unittest

from grouping.best_offer import matches_query
from grouping.models import OfferInput


class BestOfferTest(unittest.TestCase):
    def test_exact_model_before_price(self):
        for query, title, expected in [
            ('nothing phone 3a', 'Телефон Nothing Phone (3a) 8GB/128GB Белый', True),
            ('nothing phone 3a', 'Чехол для Nothing Phone 3a', False),
            ('nothing phone 3a', 'Nothing Phone 3a Lite 8/128', False),
            ('nothing phone 3a', 'Nothing Phone 3a Pro 12/256', False),
            ('nothing phone 3a', 'Nothing Phone 3 12/256', False),
            ('nothing phone 3a pro', 'Nothing Phone (3a) Pro 12/256', True),
            ('iphone 16 pro', 'Apple iPhone 16 Pro Max 128GB', False),
            ('iphone 16', 'Apple iPhone 16e 128GB', False),
            ('чехол для iphone 16', 'Чехол для Apple iPhone 16', True),
            ('nothing phone 3a 8/256 black', 'Nothing Phone (3a) 8GB/256GB Черный', True),
            ('nothing phone 3a 8/256', 'Nothing Phone 3a 8GB/128GB', False),
            ('nothing phone 3a 256 гб', 'Nothing Phone 3a 8GB/256GB', True),
            ('nothing phone 3a 256', 'Nothing Phone 3a 8GB/256GB', True),
            ('nothing phone 3a 128', 'Nothing Phone 3a 8GB/256GB', False),
            ('lego 42197', 'Конструктор LEGO Technic 42197', True),
            ('lego 42197', 'Конструктор LEGO Technic 42198', False),
            ('цемент 25 кг', 'Цемент 50 кг', False),
            ('samsung s24', 'Смартфон Samsung Galaxy S24 Ultra', False),
            ('samsung s24', 'Смартфон Samsung Galaxy S24', True),
        ]:
            with self.subTest(query=query, title=title):
                self.assertEqual(matches_query(query, OfferInput(1, title, 123)), expected)

    def test_exclude_incomparable(self):
        for facts in [{'price_kind': 'from'}, {'condition': 'used'}, {'variant_scope': 'multiple'}]:
            self.assertFalse(matches_query('lego 42197', OfferInput(1, 'LEGO 42197', 10, facts=facts)))

    def test_featured_models(self):
        from grouping.best_offer import featured_groups
        rows = [
            ('Nothing Phone (3a) 12/256GB', 1000),
            ('Смартфон Nothing Phone (3a) 12GB/256GB (белый)', 1650),
            ('Nothing Phone 3a 12/256 Black', 1500),
            ('Nothing Phone 3a 8/128', 900),
            ('Nothing Phone 3a Pro 12/256', 1160),
            ('Nothing Phone 3a Pro 12/256 Gray', 1400),
            ('Nothing Phone 3a Pro 12/256 Black', 1400),
            ('Nothing Phone 3a Lite 8/256 Black', 799),
            ('Nothing Phone 3a Lite 8/256 White', 810),
            ('Nothing Phone 3a Lite 8/128 Black', 700),
            ('Nothing Phone (3) 12/256', 500),
            ('Nothing Phone (3) 12/256', 600),
        ] + [('Защитное стекло для Nothing Phone 3a', 14)] * 4
        offers = [OfferInput(i, title, price, facts={'price_kind': 'catalog_min'} if not i else None)
                  for i, (title, price) in enumerate(rows)]
        def featured(query, batch):
            return [[g.best_offer_id, *g.other_offer_ids] for g in featured_groups(query, batch)]
        query = 'nothing phone 3a 12/256'
        self.assertEqual(featured(query, offers[::-1]), [[0]])
        self.assertEqual(featured(query + ' белый', offers[:4]), [[1]])
        self.assertEqual(featured(query, offers[:1]), [[0]])
        self.assertEqual(featured(query, offers[4:7]), [])
        self.assertEqual(featured(query, offers[5:7]), [])
        self.assertEqual(featured(query, []), [])
        self.assertEqual(featured('nothing phone 3a pro', offers)[0], [4])
        self.assertEqual(featured('lego 42197', [OfferInput(i, 'LEGO 42198', 30+i)
                                               for i in range(3)]), [[0, 1, 2]])

    def test_threshold_per_variant_and_primary(self):
        from grouping.best_offer import featured_groups
        model = 'Apple iPhone 16 128GB '
        rows = [OfferInput(i, model + color, 100+i) for i, color in enumerate(
            ('Black', 'черный', 'white', 'белый', 'White', 'Black', ''))]
        for n, expected in [(1, [[0]]), (2, [[0]]), (3, [[0]]), (4, [[0]]),
                            (5, [[0], [2, 3, 4]]), (6, [[0, 1, 5], [2, 3, 4]]),
                            (7, [[0, 1, 5], [2, 3, 4]])]:
            for batch in (rows[:n], rows[:n][::-1]):
                groups = featured_groups('iphone 16', batch)
                self.assertEqual([[g.best_offer_id, *g.other_offer_ids] for g in groups], expected)

    def test_featured_keeps_variant_even_without_query_color(self):
        from grouping.best_offer import featured_groups
        for query, model in [
            ('nothing phone 3a', 'Nothing Phone (3a) 12/256GB'),
            ('iphone 16', 'Apple iPhone 16 128GB'),
            ('samsung galaxy a56', 'Samsung Galaxy A56 5G 8/256'),
            ('sony wh-1000xm5', 'Наушники Sony WH-1000XM5'),
            ('bosch hbg536eb4', 'Духовой шкаф Bosch HBG536EB4'),
            ('матрас askona basic', 'Матрас Askona Basic 160x200'),
        ]:
            with self.subTest(query=query):
                rows = [OfferInput(i, model + color, price) for i, (color, price) in enumerate([
                    (' черный', 150), (' белый', 110), (' голубой', 120),
                    (' Black', 100), ('', 105), (' черный', 130)])]
                for batch in (rows, rows[::-1]):
                    [best] = featured_groups(query, batch)
                    self.assertEqual((best.best_offer_id, best.other_offer_ids), (3, [5, 0]))

    def test_phone_color_evidence(self):
        from grouping import group_products
        title = 'Nothing Phone 3a 12/256'
        code = {'gtin': '4006381333931'}
        for facts in ({}, code):
            rows = [OfferInput(1, title, 100, facts=facts),
                    OfferInput(2, title + ' Black', 120, facts=facts),
                    OfferInput(3, title, 130, facts={**facts, 'attributes': {'color': 'черный'}}),
                    OfferInput(4, title + ' White', 140, facts=facts),
                    OfferInput(5, title, 110, facts=facts)]
            groups = [[g.best_offer_id, *g.other_offer_ids] for g in group_products(rows)]
            self.assertEqual(groups, [[1], [5], [2, 3], [4]])
