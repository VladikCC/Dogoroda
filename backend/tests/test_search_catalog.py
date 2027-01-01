import unittest
from bs4 import BeautifulSoup
from grouping.best_offer import featured_groups
from grouping.models import OfferInput
from parsers.core import html_search_products
from parsers.furniture.pars_mersi import SEARCH


class CatalogTest(unittest.TestCase):
    def test_category_is_evidence_unless_title_contradicts_it(self):
        for path, title, yes in [
            ('divany', 'DM-MEBEL Мадрид 4', True),
            ('uglovye-divany', 'AMURA Манзано', True),
            ('divany-dlya-kuhni', 'DM-MEBEL Джаз со спальным местом', True),
            ('malogabaritnye-divany', 'Елисей Кресло-кровать', False),
            ('divany-aksessuary', 'Чехол Эко', False),
            ('krovati', 'Елисей', False),
        ]:
            with self.subTest(path=path):
                card = f"""<div class="product_item">
                <a class="product_item_title" href="/catalog/{path}/test">{title}</a>
                <span class="product_item_price">800 BYN</span></div>"""
                results = html_search_products('mersi', SEARCH, 'диван', BeautifulSoup(card, 'lxml'), SEARCH.url, True, 10)
                self.assertEqual(bool(results), yes)
                if yes:
                    self.assertEqual(results[0]['facts']['category'], 'Диван')

    def test_no_inferred_identifier(self):
        title = 'Samsung Galaxy S25 12GB/256GB Black Dual SIM EU'
        rows = [OfferInput(i, title, 900+i, shop=str(i), url=str(i),
                           facts={'ean': '4006381333931'} if i<3 else {}) for i in range(1,4)]
        self.assertFalse(any(g.other_offer_ids for g in featured_groups('samsung',rows,strict_variants=True)))
        rows.append(OfferInput(4, title, 904, shop='4', url='4', facts={'gtin': '04006381333931'}))
        groups = featured_groups('samsung',rows,strict_variants=True)
        self.assertEqual([(g.best_offer_id, g.other_offer_ids) for g in groups],[(1,[2,4])])

    def test_explicit_defaults_do_not_fill_missing_facts(self):
        for facts in ({'pack_count': 1}, {'condition': 'new'}):
            with self.subTest(facts=facts):
                rows = [OfferInput(i, 'Наушники Sony WH-1000XM5 Black', 900+i, shop=str(i), url=str(i),
                                   facts=facts if i<3 else {}) for i in range(1,4)]
                self.assertFalse(any(g.other_offer_ids for g in featured_groups('sony',rows,strict_variants=True)))
                rows.append(OfferInput(4, rows[0].title, 904, shop='4', url='4', facts=facts))
                self.assertEqual(featured_groups('sony',rows,strict_variants=True)[0].other_offer_ids,[2,4])
