from unittest import TestCase

from grouping.attributes import build_profile
from grouping.best_offer import matches_query
from grouping.models import OfferInput
from grouping.normalize import normalize_title
from grouping.search import title_matches


class MeasurementsTest(TestCase):
    def test_quoted_part_numbers_are_not_inch_sizes(self):
        for ref in ('EDL238104', 'K-0012', 'Серия 500', '58'):
            title = f'Степлер "{ref}", красный'
            with self.subTest(ref=ref):
                self.assertNotIn('inch', normalize_title(title))
                self.assertTrue(title_matches(ref, title))
        self.assertFalse(title_matches('EDL238104', 'Степлер "EDL238105"'))
        sofa = build_profile(OfferInput(1, 'Диван "Торонто 2" 219 см', 100))
        self.assertEqual(sofa.fields['collection'], 'торонто 2')

    def test_diagonals(self):
        for size in ('15,6"', '15.6″', '15.6 "', '15,6 дюймов'):
            self.assertEqual(normalize_title('Экран ' + size), 'экран 15.6inch')
        self.assertEqual(normalize_title('Штуцер 1/2"'), 'штуцер 1/2inch')
        self.assertTrue(title_matches('монитор 27"', 'Монитор 27 дюймов IPS'))


class HighlightIntentTest(TestCase):
    def test_broad_queries_avoid_accessories_but_allow_request_for_them(self):
        for q, title, explicit in [
            ('Bosch', 'Щетка стеклоочистителя Bosch 3397006949', 'щетка стеклоочистителя Bosch'),
            ('Cybex', 'Сумка Cybex Travel bag Libelle', 'сумка Cybex'),
            ('Cybex', 'Адаптеры Cybex для установки автокресла', 'адаптеры Cybex'),
            ('Yamaha', 'Yamaha GNS-MS01 Cable', 'Yamaha cable'),
            ('Bambu', 'Жидкий клей Bambu Lab для печатного стола', 'клей Bambu'),
            ('Samsung', 'Сетевое зарядное Samsung EP-TA800', 'сетевое зарядное Samsung'),
            ('Roland', 'Roland MDP-7 Stay Connecting Plate', 'Roland connecting plate'),
            ('PlayStation', 'Sony PlayStation 4 Slim 1TB + FIFA (PS4)', 'PlayStation 4 Slim FIFA'),
        ]:
            with self.subTest(title=title):
                o = OfferInput(1, title, 30)
                self.assertFalse(matches_query(q, o))
                self.assertTrue(matches_query(explicit, o))
        self.assertTrue(matches_query('PlayStation', OfferInput(2, 'Sony PlayStation 5 Slim (PS5)', 20)))
        self.assertTrue(matches_query('кабель', OfferInput(3, 'Кабель Real Cable', 5)))
