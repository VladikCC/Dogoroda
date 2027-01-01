from unittest import TestCase
from unittest.mock import Mock, patch

import requests

from parsers.core import HtmlSearch, parse_html_shop

BASE = 'https://store.example/search/'


def page(items, href='', number=1):
    rows = ''.join(f'<div class="tile"><a href="/item/{name}">{name}</a><i>22 руб.</i></div>'
                   for name in items)
    body = f'<html><body>{rows}<a href="{href}">Далее</a></body></html>'
    return Mock(content=body.encode(), headers={'Content-Type':'text/html;charset=utf-8'},
                encoding='utf-8', url=f'{BASE}?q=Sony&page={number}')


@patch('parsers.core.time.sleep', new=lambda _: None)
@patch('parsers.core.save_products', new=lambda rows: rows)
class ListingPagesTest(TestCase):
    def fetch(self, *pages, limited=False):
        self.session = Mock()
        self.session.request.side_effect = pages
        shop = HtmlSearch(BASE, 'q', '.tile', 'a', 'i', card_class='tile' if limited else None)
        return parse_html_shop('shop',shop,'Sony',session=self.session)

    def test_multiple_pages_with_overlap(self):
        for key in ('page','PAGEN_2','p'):
            rows = self.fetch(page(['Sony A','Sony B'],f'?q=Sony&amp;{key}=2'),
                              page(['Sony B','Sony C'],number=2),limited=True)
            self.assertEqual([r['title'] for r in rows],['Sony A','Sony B','Sony C'])
            self.assertEqual(self.session.request.call_args.kwargs['params'],{'q':'Sony',key:2})
            self.assertFalse(getattr(rows,'incomplete',False))

    def test_no_first_page_matches(self):
        rows = self.fetch(page(['Other'],'?q=Sony&page=2'),page(['Sony C'],number=2))
        self.assertEqual([r['title'] for r in rows],['Sony C'])

    def test_unsafe_or_irrelevant_links(self):
        for link in ['?q=Other&page=2','?page=2','/other?q=Sony&page=2',
                     '?q=Sony&page=3','?q=Sony&q=X&page=2','?q=Sony&page=2&brand=Sony',
                     '//other.example/search/?q=Sony&page=2','https://[x?q=Sony&page=2']:
            self.fetch(page(['Sony A'],link))
            self.session.request.assert_called_once()

    def test_partial(self):
        for end in (requests.Timeout(),page(['Sony A'],number=2),page([],number=2)):
            rows = self.fetch(page(['Sony A'],'?q=Sony&page=2'),end)
            self.assertEqual(len(rows),1)
            self.assertTrue(rows.incomplete)

    def test_page_limit(self):
        rows = self.fetch(*(page([f'Sony {i}'],f'?q=Sony&page={i+1}',i) for i in range(1,11)))
        self.assertGreater(len(rows),1)
        self.assertLess(len(rows),10)
        self.assertTrue(rows.incomplete)

    def test_sort_order_is_not_a_filter(self):
        rows = self.fetch(page(['Sony A'],'?q=Sony&sort_type=show_counter&PAGEN_1=2'),
                          page(['Sony B'],number=2))
        self.assertEqual(len(rows),2)
        self.assertNotIn('sort_type',self.session.request.call_args.kwargs['params'])

    def test_implicit_search_field_requires_opt_in(self):
        from parsers.games.pars_hobbygames import SEARCH
        from parsers.core import next_page_key
        from bs4 import BeautifulSoup
        for href,want in [('?page=2','page'),('?keyword=wrong&page=2',None)]:
            soup=BeautifulSoup(f'<a href="{href}">2</a>','lxml')
            self.assertEqual(next_page_key(soup,SEARCH.url,SEARCH,'Sony',2),want)

    def test_same_directory_index(self):
        from parsers.music_and_audio.pars_musicpro import SEARCH
        from parsers.core import next_page_key
        from bs4 import BeautifulSoup
        for path,want in [('/index.php','page'),('/other/index.php',None)]:
            soup=BeautifulSoup(f'<a href="{path}?dispatch=products.search&q=Sony&page=2">2</a>','lxml')
            self.assertEqual(next_page_key(soup,SEARCH.url,SEARCH,'Sony',2),want)

    def test_redirect_to_catalog_preserves_directory(self):
        for domain in ('store.example', 'elsewhere.example'):
            one = page(['Sony A'],'?PAGEN_1=2')
            one.url = f'https://{domain}/catalog/sony/'
            session=Mock()
            session.request.side_effect=[one,page(['Sony B'],number=2)]
            shop=HtmlSearch(BASE, 'q', '.tile','a','i', catalog_redirect=True)
            rows=parse_html_shop('shop',shop,'Sony',session=session)
            if domain=='store.example':
                self.assertEqual(len(rows),2)
                self.assertEqual(session.request.call_args.args[1], one.url)
                self.assertEqual(session.request.call_args.kwargs['params'],{'PAGEN_1':2})
            else:
                session.request.assert_called_once()
