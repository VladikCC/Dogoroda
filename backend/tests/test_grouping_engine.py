from itertools import permutations
import unittest

from grouping import OfferInput, group_products
from test_grouping_cases import cases


def groups(rows):
    return [(g.best_offer_id, *g.other_offer_ids) for g in group_products(rows)]


class GroupTest(unittest.TestCase):
    def test_examples(self):
        titles = ['Телефон Nothing Phone (3a) 8/256 black', 'Nothing Phone (3a) 8/256GB черный',
                  'Nothing Phone (3a)', 'Nothing Phone (3a) Lite 8/256', 'Nothing Phone (3a) Lite 12/512']
        rows = [OfferInput(i, title, 100 - i) for i, title in enumerate(titles, 1)]
        for order in permutations(rows):
            self.assertEqual(groups(order), [(5,), (4,), (3,), (2, 1)])
        rows = [OfferInput(i, 'Nothing Phone 3a ' + ('', 'Pro', 'Lite')[i // 10] + ' 8/256 black',
                           30 - i, shop=str(i % 10)) for i in range(30)]
        self.assertEqual(groups(rows), [tuple(range(n, n - 10, -1)) for n in (29, 19, 9)])

    def test_audit(self):
        rows = cases('cases')
        offers = [OfferInput(r['id'], r['title'], r['price'], shop=r['shop']) for r in rows]
        expected = {}
        for r in rows:
            expected.setdefault(r['group'], set()).add(r['id'])
        self.assertCountEqual([set(g) for g in groups(offers)], list(expected.values()))

    def test_ambiguity_and_price(self):
        name = 'Nothing Phone 3a'
        data = [OfferInput(i, name + suffix, 100) for i, suffix in
                enumerate((' 8/256', '', ' 12/512'))]
        self.assertEqual(len(groups(data)), 3)
        rows = [OfferInput(i, name + ' 8/256 black', price, shop='a', url=url) for i, price, url in
                [(1, '12.30', 'c'), (2, '12.30', 'b'), (3, '12.29', 'z')]]
        self.assertEqual(groups(rows), [(3, 2, 1)])
        for p in (0, -1, 'NaN', 'Infinity'):
            self.assertEqual(len(groups(rows + [OfferInput(4, rows[0].title, p)])), 2)

    def test_no_bridge(self):
        title = 'Nothing Phone 3a 8/256 black'
        rows = [OfferInput(i, title, 100, facts={'gtin': code}) for i, code in
                enumerate(('4006381333931', None, '5012345678900'))]
        for order in permutations(rows):
            self.assertEqual(len(groups(order)), 3)

    def test_hot_bucket_keeps_exact_pairs_with_bounded_work(self):
        from grouping.candidates import Stats
        stats = Stats()
        items = [OfferInput(i, f'Nothing Phone 3a 8/256 black ревизия {i}', 100) for i in range(300)]
        items.append(OfferInput(300, 'Телефон Nothing Phone 3a 8/256ГБ черный ревизия 200', 100))
        result = group_products(items, stats=stats)
        self.assertIn((200, 300), [(g.best_offer_id, *g.other_offer_ids) for g in result])
        self.assertLess(stats.comparisons, 300 * 20)

    def test_no_model_code_or_quantity_loss(self):
        for a, b in [
            ('Духовой шкаф Bosch Serie 6 HBG536EB4 2', 'Духовой шкаф Bosch Serie 6 HBG536EB4 3'),
            ('Apple iPhone 15 Pro 128GB', 'Apple iPhone 15 Pro 128GB комплект 2'),
            ('Apple iPhone 15 128GB', 'Apple iPhone 15 128GB 128GB'),
            ('Canon EOS RP Kit', 'Canon EOS RP Kit'),
            ('Ноутбук ThinkPad T570', 'Ноутбук ThinkPad T570'),
        ]:
            with self.subTest(a=a, b=b):
                self.assertEqual(len(groups([OfferInput(1, a, 2), OfferInput(2, b, 3)])), 2)

    def test_supported_families_from_titles(self):
        for a, b in [
            ('Смартфон Samsung Galaxy A56 5G 8GB 256GB черный', 'Samsung Galaxy A56 5G 8/256 black'),
            ('Ноутбук Lenovo ThinkPad T570 Core i5-7200U 8/256',
             'Ноутбук Lenovo ThinkPad T570 Core i5-7200U 8GB/256GB'),
            ('Цемент БЦК М500 25 кг', 'Портландцемент БЦК М500 25000 г'),
            ('Матрас Askona Basic 120x200', 'Матрас Аскона Basic 120 × 200'),
            ('Книга ISBN 978-0-306-40615-7', 'Книга ISBN 0-306-40615-2'),
            ('Конструктор LEGO Technic 42197', 'LEGO Technic 42197'),
            ('Смартфон Nothing Phone 3a 8 + 256 GB черный', 'Nothing Phone (3a) 8/256 black'),
        ]:
            with self.subTest(a=a, b=b):
                self.assertEqual(len(groups([OfferInput(1, a, 2), OfferInput(2, b, 3)])), 1)

    def test_hard_negatives(self):
        for a, b in [
            ('Манчкин Делюкс', 'Манчкин: Мемы'), ('Диван Куби А 2ML.6MR', 'Диван Куби А 3MT'),
            ('Матрас Askona Basic 120x200', 'Матрас Askona Basic 200x120'),
            ('Цемент БЦК М500 25 кг', 'Цемент БЦК М500 25 кг за кг'),
            ('Ноутбук Lenovo T570 8/256', 'Ноутбук Lenovo T570 8/256'),
            ('Смартфон Samsung S24 8/256', 'Смартфон Samsung S24 8/256 восстановленный'),
            ('Смартфон Samsung S24 8/256', 'Смартфон Samsung S24 8/256 2 шт'),
            ('Смартфон Samsung S24 8/256', 'Смартфон Samsung S24 8/256 без комплекта'),
            ('Apple iPhone 15 Pro 128GB', 'Apple iPhone 15 Pro Max 128GB'),
            ('Смартфон Nothing Phone 3a 8/256 White', 'Смартфон Nothing Phone 3a 8/256 Black'),
        ]:
            with self.subTest(a=a, b=b):
                self.assertEqual(len(groups([OfferInput(1, a, 2), OfferInput(2, b, 3)])), 2)

    def test_vendor_metadata_does_not_multiply_comparisons(self):
        from grouping.candidates import Stats
        stats = Stats()
        items = [OfferInput(i, 'Nothing Phone 3a 8/256 black', 100,
                            facts={'manufacturer_code': str(i)}) for i in range(150)]
        [group] = group_products(items, stats=stats)
        self.assertEqual(group.offers_count, 150)
        self.assertLess(stats.comparisons, 150)
