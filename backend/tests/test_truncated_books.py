import unittest
from unittest.mock import patch, Mock

from parsers.books_and_stationery.pars_chitatel import parse_chitatel
from parsers.matching import matches_search


class BookSearch(unittest.TestCase):
    def test_grade_and_subject_in_belarusian(self):
        title = 'Сшытак для лабараторных і практычных работ па біялогіі для 8 класа'
        for query in ('Биология. 8 класс.', 'тетрадь для лабораторных и практических'):
            self.assertTrue(matches_search(query, title))
        self.assertFalse(matches_search('Биология. 9 класс.', title))
        self.assertFalse(matches_search('Биология. 8 класс.', title, False))

    @patch('parsers.core.save_products', side_effect=lambda rows: rows)
    @patch('requests.request')
    @patch('requests.get')
    def test_complete_only_truncated_titles(self, detail, search, save):
        search.return_value.url = 'https://chitatel.by/searchnew'
        search.return_value.headers = {}
        search.return_value.content = ('<meta charset="utf-8">' + ''.join(
            f'<div class="w-product-item"><div class="frame"><a class="product-name__link" href="{link}">'
            f'<div class="name">{name}</div><div class="description">Автор (2026)</div></a>'
            '<div class="w-price"><div class="price">6.00 BYN</div></div></div></div>'
            for link, name in [('/catalog/book/100', 'Биология. Тетрадь ...'),
                               ('https://other.invalid/catalog/book/2', 'Биология. Тетрадь ...'),
                               ('/catalog/book/3', 'Биология. 10 класс'),
                               ('/catalog/book/4', 'Биология. Тетрадь ...')])).encode()
        detail.side_effect = [Mock(status_code=200, content='<meta charset="utf-8"><h1>Биология. Тетрадь 8 класс</h1>'.encode()),
                              Mock(status_code=200, content='<meta charset="utf-8"><h1>Иное издание. Биология 8 класс</h1>'.encode())]
        [book] = parse_chitatel('Биология 8 класс')
        self.assertEqual(detail.call_count, 2)
        self.assertFalse(detail.call_args.kwargs['allow_redirects'])
        self.assertEqual(book['title'], 'Биология. Тетрадь 8 класс Автор (2026)')
