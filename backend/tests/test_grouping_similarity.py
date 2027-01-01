import tempfile
import unittest
from pathlib import Path

from grouping.similarity import compare, verdict, jaccard
from grouping.weights import Weights, build_weights
from test_grouping_normalize import profile


class SimilarityTest(unittest.TestCase):
    def test_decisions(self):
        for score, expected in [(69.99, 'different'), (70, 'similar'), (84.99, 'similar'),
                                (85, 'unconfirmed'), (94.99, 'unconfirmed'), (95, 'weighted'), (100, 'weighted')]:
            self.assertEqual(verdict(score, 95, False).reason, expected)
        self.assertTrue(verdict(85, 95, True).is_same)
        self.assertFalse(verdict(96, 97, False).is_same)
        self.assertEqual(jaccard({}, {}), 0)
        self.assertAlmostEqual(jaccard({'same': 55, 'a': 1}, {'same': 55, 'b': 1}), 96.49, places=2)

    def test_symmetric_and_guard_first(self):
        for a, b, same in [
            ('Телефон Nothing Phone 3a 8/256 blue', 'Смартфон Nothing Phone (3a) 8/256 GB синий', True),
            ('Смартфон Nothing Phone 3a', 'Смартфон Nothing Phone 3a', False),
            ('Nothing Phone 3a 8/256', 'Nothing Phone 3a 8/256 5G', False),
            ('Наушники Sony WH-1000XM5 беспроводные', 'Наушники Sony WH-1000XM5 беспроводны', False),
            ('Наушники Sony WH-1000XM5 black беспроводные', 'Наушники Sony WH-1000XM5 black беспроводны', True),
            ('Смартфон Samsung Galaxy S24 8/256', 'Смартфон Samsung Galaxy S24+ 8/256', False),
            ('Манчкин', 'Манчкин Делюкс', False),
        ]:
            left, right = profile(a), profile(b)
            decision = compare(left, right, Weights())
            self.assertEqual(decision, compare(right, left, Weights()))
            self.assertEqual(decision.is_same, same, (a, b, decision))

    def test_weights_roundtrip(self):
        w = build_weights(['samsung samsung a12', 'samsung a13'])
        self.assertGreater(w.values['a12'], w.values['samsung'])
        self.assertEqual(w.values['samsung'], 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'weights.json'
            self.assertEqual(Weights.load(path), Weights())
            w.save(path)
            self.assertEqual(w, Weights.load(path))
            path.write_text('{"version":0}')
            self.assertEqual(Weights.load(path), Weights())
