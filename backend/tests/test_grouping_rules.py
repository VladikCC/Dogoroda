import unittest

from grouping.rules import guard
from test_grouping_normalize import profile


class RulesTest(unittest.TestCase):
    def test_strict_conflicts(self):
        for a, b in [
            ('Nothing Phone 3a 8/256', 'Nothing Phone 3a Lite 8/256'),
            ('Nothing Phone 3a 8/256', 'Nothing Phone 3a 12/256'),
            ('Nothing Phone 3a 8/256', 'Nothing Phone 3a 8/256 белый'),
            ('Nothing Phone 3a 8/256 black', 'Nothing Phone 3a 8/256 white'),
            ('Nothing Phone 3a 8/256', 'Nothing Phone 3a eSIM 8/256'),
            ('Nothing Phone 3a 8/256', 'Чехол для Nothing Phone 3a 8/256'),
            ('Nothing Phone 3a 8/256', 'Nothing Phone 3a 8/256 защитное стекло'),
            ('Кабель ВВГ-Пнг(А)-LS 3х2,5', 'Кабель ВВГ-Пнг(А)-LS 3х1,5'),
            ('Матрас Action Classic 120×200', 'Матрас Action Classic 140×200'),
            ('Цемент М500 25 кг', 'Цемент М500 50 кг'),
            ('LEGO 42197', 'LEGO 42198'),
            ('Canon EOS RP Body', 'Canon EOS RP Kit'),
            ('Ваза', 'Ваза'), ('Thinkpad T570 б/у', 'Thinkpad T570 б/у'),
            ('Nothing Phone 3a', 'Nothing Phone 3a 8/256'),
        ]:
            with self.subTest(a=a, b=b):
                self.assertFalse(guard(profile(a), profile(b)).is_same)

    def test_code_vs_missing_or_conflict(self):
        def coded(title, **facts):
            return profile(title, gtin='4006381333931', **facts)
        a = coded('Nothing Phone 3a 8/256')
        self.assertFalse(guard(a, coded('Nothing Phone 3a')).is_same)
        self.assertFalse(guard(a, coded('Nothing Phone 3a 8/128')).is_same)
        self.assertFalse(guard(a, coded('Nothing Phone 3a 8/256', price_kind='from')).is_same)
        self.assertFalse(guard(coded('Плитка', sell_unit='шт'), coded('Плитка', sell_unit='м²')).is_same)
        self.assertIsNone(guard(profile('Nothing Phone (3a) 8/256 black'), profile('Nothing Phone 3a 8/256GB черный')))

    def test_incomplete_or_conflicting_offers(self):
        title = 'Nothing Phone 3a 8/256'
        code = {'gtin': '4006381333931'}
        for left, right in [
            (profile(title), profile(title, category='Чехлы для телефонов')),
            (profile(title), profile(title + ' 12/512')),
            (profile(title + ' 2 шт', pack_count=1), profile(title + ' 2 шт', pack_count=2)),
            (profile('Canon EOS R6 Kit'), profile('Canon EOS R6 Kit')),
            (profile(title + ' комплект'), profile(title + ' комплект')),
            (profile('Объектив Canon EOS R6 Kit 24-105mm', **code), profile('Canon EOS R6 Kit 24-105mm', **code)),
            (profile(title + ' в рассрочку'), profile(title + ' в рассрочку')),
            (profile(title + ' с картой'), profile(title + ' с картой')),
        ]:
            with self.subTest(left=left.title, right=right.title):
                decision = guard(left, right)
                self.assertIsNotNone(decision)
                self.assertFalse(decision.is_same)
