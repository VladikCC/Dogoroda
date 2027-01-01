from unittest import TestCase
from unittest.mock import patch

from grouping import best_offer
from grouping.models import OfferInput


class PrimaryWorkTest(TestCase):
    def test_only_better_price_keys_recheck_eligibility(self):
        rows = [OfferInput(i, 'Конструктор LEGO 42197', i+1, shop=str(i)) for i in range(120)]
        rows += [OfferInput(120, 'LEGO 42198', 0.1), OfferInput(121, 'LEGO 42197', 1, shop='!')]
        with patch.object(best_offer, '_matches', wraps=best_offer._matches) as match:
            groups = best_offer.featured_groups('lego 42197', rows, strict_variants=True)
            self.assertEqual(groups[0].best_offer_id, 121)
            self.assertEqual(len(groups[0].other_offer_ids), 120)
            self.assertEqual(match.call_count, 3)
        self.assertEqual(groups, best_offer.featured_groups('lego 42197', rows[::-1], strict_variants=True))
