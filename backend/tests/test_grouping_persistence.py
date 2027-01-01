import unittest
from unittest.mock import patch

from bs4 import BeautifulSoup
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import sessionmaker

from database import db_config as db
from parsers.offers import Offer, save_offers
from parsers.core import HtmlSearch, html_search_products


class PersistenceTest(unittest.TestCase):
    def setUp(self):
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        for key, value in [('SessionLocal', sessionmaker(bind=engine)), ('engine', engine)]:
            p = patch.object(db, key, value)
            p.start()
            self.addCleanup(p.stop)
        db.init_db()

    def test_existing_table(self):
        with db.engine.begin() as conn:
            conn.execute(text("ALTER TABLE products DROP COLUMN facts"))
        db.init_db()
        db.init_db()
        self.assertIn("facts", [x['name'] for x in inspect(db.engine).get_columns('products')])

    def test_mixed_batch_and_replacement(self):
        base = "https://example.org"
        rows = [Offer("LEGO 42197", 30, f"/toy?variant={n}") for n in range(500)]
        rows.append(Offer("LEGO 42197", "от 42", "/toy", "", 4, {"brand": "Lego"}))
        products = save_offers("example", base, "lego", rows, False, 10)
        self.assertEqual(len(products), 501)
        self.assertEqual(products[-1].facts, {"brand": "Lego", "price_kind": "from"})
        update = save_offers("example", base, "lego", [Offer("Lego 42198", 35, "/toy")], False, 10)
        self.assertEqual(products[-1].id, update[0].id)
        self.assertIsNone(update[0].facts)

    def test_html_terms(self):
        base = "https://example.org"
        for raw, wanted in [('от25 BYN', {'price_kind': 'from'}), ('от 300 руб.', {'price_kind': 'from'}), ('300 BYN/шт.', {'sell_unit': 'шт'})]:
            config = HtmlSearch(base, "q", "div", "a", "span", price_prefix="от ")
            html = BeautifulSoup(f'<div><a href="/1">LEGO</a><span>{raw}</span></div>', "html.parser")
            [row] = html_search_products("test", config, "lego", html, base, False, 10)
            self.assertEqual(row['facts'], wanted)
