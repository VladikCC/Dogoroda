import unittest
from unittest.mock import patch

import requests
from grouping.best_offer import matches_query
from grouping.models import OfferInput
from parsers.music_and_audio.pars_musicshop import parse_musicshop


def response(html):
    r = requests.Response()
    r.status_code = 200
    r.url = 'https://musicshop.by/catalog/'
    r._content = ('<meta charset="utf-8">' + html).encode()
    return r


def card(title, slug):
    return f'''<div class="catalog-block__inner">
        <a class="js-popup-title" href="/catalog/{slug}/">{title}</a>
        <div class="price__new-val"><meta itemprop="price" content="790.0"></div></div>'''


class MusicRoleTest(unittest.TestCase):
    def search(self, query, title, slug, description, heading=None):
        detail = response(f'<h1>{heading or title}</h1><meta itemprop="description" content="{description}">')
        with patch('requests.request', return_value=response(card(title, slug))), \
                patch('requests.get', return_value=detail) as visit, \
                patch('parsers.core.save_products', side_effect=lambda rows: rows):
            rows = parse_musicshop(query)
            self.assertLessEqual(visit.call_count, 1)
            if visit.called:
                self.assertFalse(visit.call_args.kwargs['allow_redirects'])
            return [OfferInput(1, r['title'], r['price'], shop='musicshop', facts=r.get('facts')) for r in rows]

    def test_heading_conflicts_with_description(self):
        title = 'Цифровое пианино Yamaha L-515 WH'
        details = 'Стойка\nДля Yamaha P-515 / P-525\nЦвет белый'
        [stand] = self.search('Yamaha', title, 'stand-white', details)
        self.assertNotIn('пианино', stand.title.lower())
        self.assertIn('Стойка', stand.title)
        self.assertFalse(matches_query('Yamaha', stand))
        self.assertTrue(matches_query('Yamaha L-515 WH', stand))
        self.assertFalse(self.search('пианино Yamaha', title, 'stand-white', details))

    def test_real_instrument_and_unrelated_page(self):
        title = 'Электрогитара Yamaha Pacifica 112'
        [instrument] = self.search('Yamaha', title, 'guitar', 'Электрогитара\nКорпус из ольхи')
        self.assertTrue(matches_query('Yamaha', instrument))
        [unknown] = self.search('Yamaha', title, 'bad-link', 'Стойка', 'Другая модель')
        self.assertEqual(unknown.title, title)
        self.assertFalse(matches_query('Yamaha', unknown))

    def test_identification_required_for_broad_search(self):
        title = 'Roland CYM-10 Cymbal Part Set'
        [component] = self.search('Roland', title, 'component', 'Комплектующие')
        self.assertFalse(matches_query('Roland', component))
        self.assertTrue(matches_query('Roland CYM-10', component))

    def test_limit_and_failure(self):
        cards = ''.join(card(f'Пианино Yamaha P{i}', f'piano-{i}') for i in range(10))
        with patch('requests.request', return_value=response(cards)), \
                patch('requests.get', side_effect=requests.Timeout()) as visit, \
                patch('parsers.core.save_products', side_effect=lambda rows: rows):
            rows = parse_musicshop('Yamaha')
            self.assertEqual(len(rows), 10)
            self.assertEqual(visit.call_count, 1)

    def test_instrument_after_first_five_and_unclassified_parts(self):
        title = 'Цифровое пианино Yamaha Y100'
        cards = ''.join(card(f'Yamaha X{i}', f'part-{i}') for i in range(6)) + card(title, 'instrument')
        def page(url, **kwargs):
            if url.endswith('/instrument/'):
                return response(f'<h1>{title}</h1><meta itemprop="description" content="Цифровое пианино">')
            idx = url.rstrip('/').split('-')[-1]
            return response(f'<h1>Yamaha X{idx}</h1><meta itemprop="description" content="Винт крепления">')
        with patch('requests.request', return_value=response(cards)), \
                patch('requests.get', side_effect=page) as visit, \
                patch('parsers.core.save_products', side_effect=lambda rows: rows):
            rows = parse_musicshop('Yamaha')
            self.assertLessEqual(visit.call_count, 5)
            self.assertEqual(len(rows), 7)
            self.assertEqual([r['title'] for r in rows if matches_query('Yamaha', OfferInput(
                1, r['title'], r['price'], facts=r.get('facts')))], [title])
