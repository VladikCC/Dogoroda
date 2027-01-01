import json
from pathlib import Path
import unittest


def cases(name):
    file = Path(__file__).parent / 'fixtures' / 'grouping' / (name + '.json')
    return json.loads(file.read_text(encoding="utf-8"))


class FixtureTest(unittest.TestCase):
    def test_partition(self):
        training, holdout = cases("cases"), cases("holdout")
        self.assertEqual(len(training), 70)
        self.assertEqual(len({x["group"] for x in training}), 36)
        self.assertFalse({x["group"] for x in training} & {x["group"] for x in holdout})
        for rows in training, holdout:
            self.assertTrue(rows)
            self.assertEqual(len(rows), len({r["id"] for r in rows}))
            for r in rows:
                self.assertTrue(all(r[k] for k in ("title", "shop", "price", "group", "basis")))
                self.assertIn(r["confidence"], ("reviewed", "unknown", "synthetic"))
