from unittest import TestCase

from grouping import OfferInput, group_products
from grouping.best_offer import featured_groups, matches_query


class CatalogConditionTest(TestCase):
    def test_missing_condition_in_old_records(self):
        title = 'Холодильник Bosch KGN39VIEB'
        ordinary = [OfferInput(i, title, 1200 + i, shop='shop' + str(i)) for i in range(1, 4)]
        for shop in ('btbu', 'ucenenka', 'naskidke'):
            with self.subTest(shop=shop):
                old = OfferInput(4, title, 100, shop=shop)
                for batch in [[old, *ordinary], [*ordinary, old]]:
                    self.assertEqual([g.offers_count for g in group_products(batch)], [1, 3])
                    best, = featured_groups('Bosch', batch, strict_variants=True)
                    self.assertEqual((best.best_offer_id, best.other_offer_ids), (1, [2, 3]))
                self.assertFalse(matches_query('Bosch', old))
                self.assertTrue(matches_query('Bosch', OfferInput(5, title, 1200, shop=shop,
                                                                 facts={'condition': 'new'})))
                self.assertTrue(matches_query('Bosch', ordinary[0]))
