import unittest

from bs4 import BeautifulSoup
from parsers.books_and_stationery.pars_delovoy import SEARCH
from parsers.core import html_search_products


class HighlightTitles(unittest.TestCase):
    def test_partial_highlight_is_not_a_word_boundary(self):
        for query, html, expected in (
            ('ручка', '<b>Ручк</b>а шариковая Linc', 'Ручка шариковая Linc'),
            ('бумага', '<b>Бумаг</b>а офисная', 'Бумага офисная'),
            ('папка', '<b>Папк</b>а-регистратор', 'Папка-регистратор'),
            ('степлер', 'Анти<b>степлер</b> Workmate', None),
            ('степлер', '<b>Степлер</b> Office Space', 'Степлер Office Space'),
        ):
            with self.subTest(query=query, html=html):
                soup = BeautifulSoup(f'''<table><tr class="productItem">
                    <td class="title_desktop"><a href="/catalog/700.html?TOVID=344014">{html}</a></td>
                    <td class="prcs_price"><span class="price">1,50</span></td>
                    </tr></table>''', 'lxml')
                rows = html_search_products('delovoy', SEARCH, query, soup, SEARCH.url, False, 0)
                self.assertEqual([r['title'] for r in rows], [expected] if expected else [])
                if rows:
                    self.assertTrue(rows[0]['product_url'].endswith('?TOVID=344014'))
