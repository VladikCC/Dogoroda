import unittest

from grouping.attributes import build_profile
from grouping.identifiers import verified_ids
from grouping.models import OfferInput
from grouping.normalize import normalize_title


def profile(title, **facts):
    return build_profile(OfferInput(1, title, 100, facts=facts))


class NormalizationTest(unittest.TestCase):
    def test_units_and_codes(self):
        for a, b in [('0,5 кг', '500 г'), ('2 кВт', '2000 Вт'), ('2 л', '2000 ml'),
                     ('3х1,5', '3×1.5'), ('1.5 ghz', '1500 МГц')]:
            self.assertEqual(normalize_title(a), normalize_title(b))
        for a, b in [('2 × 500 г', '1 кг'), ('3х2,5', '3х1,5'), ('2ML.6MR', '3MT'),
                     ('WH-001', 'WH-01'), ('10+', '10'), ('A.2', 'A2')]:
            self.assertNotEqual(normalize_title(a), normalize_title(b))

    def test_memory(self):
        for form in ('8/256', '8GB/256GB', '8/256 ГБ', '8 Гб / 256 Гб'):
            p = profile('Телефон Nothing Phone (3a) ' + form + ' чёрный')
            self.assertEqual((p.fields['ram'], p.fields['storage'], p.fields['color']), ('8', '256', 'black'))
        self.assertNotIn('ram', profile('Шина 205/55 R16').fields)
        self.assertIn('ram', profile('Nothing Phone 3a 8/256', attributes={'ram': 12}).conflicts)

    def test_codes(self):
        self.assertEqual(verified_ids({'isbn': '0-306-40615-2'}), verified_ids({'isbn': '9780306406157'}))
        self.assertTrue(verified_ids({'isbn': '9780306406157'}))
        self.assertFalse(verified_ids({'isbn': '9780306406150', 'gtin': '4006381333932'}))
        self.assertTrue(verified_ids({'gtin': '4006381333931'}))
        self.assertFalse(verified_ids({'sku': '23', 'manufacturer_code': '23', 'brand': 'Sony'}))
        self.assertTrue(verified_ids({'manufacturer_code': 'ABC-01', 'brand': 'Sony', 'code_scope': 'variant'}))
