from itertools import permutations
import unittest

from grouping.attributes import build_profile
from grouping.best_offer import featured_groups
from grouping.models import OfferInput


class CatalogIdentityTest(unittest.TestCase):
    def test_fractional_storage(self):
        for cap,value in [('3.84TB','3.84tb'),('1,92 ТБ','1.92tb'),('960 ГБ','960')]:
            with self.subTest(cap=cap):
                p=build_profile(OfferInput(1,'SSD Samsung PM9A3 '+cap,10))
                self.assertEqual(p.fields.get('storage'),value)

    def test_verified_sku_with_different_category_labels(self):
        for first, second, third, extra in [
            ('SSD Samsung PM9A3 3.84TB MZQL23T8HCLS-00A07',
             'Samsung PM9A3 3,84 ТБ MZQL23T8HCLS-00A07',
             'SSD диск Samsung PM9A3 3.84TB MZQL23T8HCLS-00A07',
             'Samsung PM9A3 3.84TB MZQL23T8HCLS-00B07'),
            ('Samsung 990 Pro 1TB MZ-V9P1T0BW', 'SSD Samsung 990 Pro 1TB MZ-V9P1T0BW',
             'Жесткий диск SSD 1Tb Samsung 990 PRO (MZ-V9P1T0BW)',
             'SSD Samsung 990 Pro с радиатором 1TB MZ-V9P1T0BW'),
            ('Samsung 32GB DDR4 PC4-25600 M393A4K40EB3-CWE',
             'Оперативная память Samsung 32GB DDR4 PC4-25600 M393A4K40EB3-CWE',
             'Оперативная память Samsung 32GB DDR4 PC4-25600 (M393A4K40EB3-CWE)',
             'Оперативная память Samsung 32GB DDR4 PC4-25600 RDIMM M393A4K40EB3-CWE'),
            ('Samsung QM32C LH32QMCEBGCXCI','Информационная панель Samsung QM32C LH32QMCEBGCXCI',
             'Информационная панель Samsung QM32C (LH32QMCEBGCXCI)',
             'Информационная панель Samsung QM32C LH32QMCEBGCXEN'),
            ('Монитор Samsung ViewFinity S6 LS27D604UAIXCI','Монитор Samsung ViewFinity S6 S60UD LS27D604UAIXCI',
             'Монитор Samsung ViewFinity S6 (LS27D604UAIXCI)','Монитор Samsung ViewFinity S6 LS27D604UAIXCI Black'),
        ]:
            with self.subTest(title=first):
                rows=[OfferInput(i,t,100-i,shop=str(i)) for i,t in enumerate((first,second,third,extra),1)]
                for order in permutations(rows):
                    groups=featured_groups('samsung',order,strict_variants=True)
                    self.assertEqual([[g.best_offer_id,*g.other_offer_ids] for g in groups if g.other_offer_ids],
                                     [[3,2,1]])

    def test_no_assumption_from_capacity_or_family(self):
        for title in ['Samsung PM9A3 1TB','Samsung SSD 1TB','Samsung 990 Pro 1TB',
                      'Samsung 32GB DDR4 PC4-25600', 'Samsung QM32C']:
            with self.subTest(title=title):
                rows=[OfferInput(i,title,100+i) for i in range(3)]
                self.assertFalse(any(g.other_offer_ids for g in featured_groups('samsung',rows,strict_variants=True)))

    def test_regional_code_after_series(self):
        titles = ['Пылесос Samsung VCC8874H35/XEV', 'Пылесос Samsung RAMBO SC88 (VCC8874H35/XEV)',
                  'Пылесос Samsung VCC8874H35/XEV', 'Пылесос Samsung RAMBO SC88 (VCC8874H35/XEU)']
        rows = [OfferInput(i,t,100+i) for i,t in enumerate(titles,1)]
        self.assertEqual(featured_groups('samsung',rows,strict_variants=True)[0].other_offer_ids,[2,3])
