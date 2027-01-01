from unittest import TestCase

from grouping import OfferInput
from grouping.attributes import build_profile
from grouping.best_offer import featured_groups


class CameraKitTest(TestCase):
    def test_equivalent_optics_and_distinct_kits(self):
        titles = [
            'Фотоаппарат Canon EOS RP Kit RF 24-105mm F4-7.1 IS STM',
            'Фотоаппарат беззеркальный Canon EOS RP Kit RF 24-105 f/4-7.1 IS STM',
            'Беззеркальный фотоаппарат Canon EOS RP Kit RF 24-105mm f/4-7.1 IS STM',
            'Фотоаппарат Canon EOS RP Kit RF 24-105mm F4 L IS USM',
            'Фотоаппарат Canon EOS RP Kit RF 24-105mm F4-7.1 IS STM + адаптер',
            'Фотоаппарат Canon EOS RP Kit 24-105mm F4-7.1 IS STM',
            'Фотоаппарат Canon EOS RP Kit RF 24-105mm',
            'Фотоаппарат Canon EOS R8 Kit RF 24-105mm F4-7.1 IS STM',
            'Фотоаппарат Canon EOS RP Kit EF 24-105mm F4-7.1 IS STM',
        ]
        rows = [OfferInput(i, t, p) for i,(t,p) in enumerate(zip(titles,[4199.90,2911.99,2915]+[500]*6))]
        for batch in (rows, rows[::-1]):
            groups = featured_groups('Canon', batch, strict_variants=True)
            self.assertEqual([(g.best_offer_id, g.other_offer_ids) for g in groups if g.other_offer_ids],
                             [(1, [2, 0])])
        self.assertEqual(build_profile(rows[0]).fields['model'], 'eos rp')
        self.assertFalse(any(g.other_offer_ids for g in featured_groups('Canon', rows[1:], strict_variants=True)))

    def test_three_incomplete_kits_do_not_identify_a_lens(self):
        for lens in ('RF 24-105mm', '24-105mm', 'RF 24-105mm F4-7.1', '24-105mm F4-7.1 IS STM'):
            rows = [OfferInput(i, 'Фотоаппарат Canon EOS RP Kit ' + lens, 100) for i in range(3)]
            self.assertFalse(any(g.other_offer_ids for g in featured_groups('Canon', rows, strict_variants=True)))

    def test_distinct_camera_generations(self):
        base = 'Canon EOS R6 Mark {} Kit RF 24-105mm f/4-7.1 IS STM'
        rows = [OfferInput(i,base.format(x),100) for i,x in enumerate(('II','III','II'))]
        self.assertFalse(any(g.other_offer_ids for g in featured_groups('Canon', rows, strict_variants=True)))
