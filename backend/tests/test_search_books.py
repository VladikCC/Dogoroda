import unittest
from bs4 import BeautifulSoup
from parsers.books_and_stationery.pars_belkniga import SEARCH
from parsers.core import html_search_products
from grouping.search import title_matches


class BookMetadataTest(unittest.TestCase):
    def test_inflected_surname_and_typo(self):
        for query, title, expected in [
            ('пушикн', 'Сказки Пушкина в картинках', True),
            ('пушин', 'Сказки Пушкина в картинках', True),
            ('рассказы чехвоа', 'Рассказы Чехова', True),
            ('лермнотов', 'Стихотворения Лермонтова', True),
            ('лермнотов', 'Стихотворения Некрасова', False),
            ('пушин', 'Улица Пушкина', False),
        ]:
            with self.subTest(query=query):
                self.assertEqual(title_matches(query, title), expected)
                self.assertFalse(title_matches(query, title, fuzzy=False))

    def search(self, query, title, author, label="Автор"):
        card = f"""<div class="catalog_item_wrapp">
          <div class="properties__item"><div class="properties__title">{label}</div>
            <div class="properties__value">{author}</div></div>
          <div class="item-title"><a href="/catalog/tale/">{title}</a></div>
          <div class="cost"><span class="price" data-currency="BYN" data-value="25"></span></div>
        </div>"""
        return html_search_products('belkniga', SEARCH, query, BeautifulSoup(card, 'lxml'), SEARCH.url, True, 10)

    def test_author_in_listing(self):
        for query, title, author in [
            ('Сказки Пушкин А.С.', 'Сказки', 'Пушкин А.С.'),
            ('Пушкин', 'The Queen of Spades', 'Александр Пушкин'),
            ('Туве Янссон', 'Муми-тролль и комета', 'Туве Янссон'),
        ]:
            with self.subTest(query=query):
                row, = self.search(query, title, author)
                self.assertTrue(title_matches(query, row['title']))
                self.assertEqual(row['title'].count(author), 1)
        self.assertFalse(self.search('Гоголь', 'Ревизор', 'Гоголь', 'Издательство'))
        self.assertFalse(self.search('Сказки Пушкин А.С.', 'Сказки', 'Пушкин В.Л.'))
        row, = self.search('Сказки', 'Сказки', '')
        self.assertEqual(row['title'], 'Сказки')
        row, = self.search('Сказки', 'Сказки Пушкин А.С.', 'Пушкин А.С.')
        self.assertEqual(row['title'], 'Сказки Пушкин А.С.')
