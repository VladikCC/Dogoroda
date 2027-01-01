import unittest
from bs4 import BeautifulSoup
from grouping.models import OfferInput
from grouping.best_offer import featured_groups
from parsers.core import HtmlSearch, html_search_price


class SearchFollowup(unittest.TestCase):
    def test_order_price_is_visible_but_ineligible(self):
        shop = HtmlSearch('https://example.org', 'q', '.card', 'a', '.price')
        for raw, wanted in [('7 040 р. Под заказ', '7040'), ('319.00 BYN Под заказ', '319.00'),
                            ('0 руб. Под заказ', None), ('Под заказ', None),
                            ('99 р. в месяц Под заказ', None), ('от 123 руб. Под заказ', None)]:
            with self.subTest(raw=raw):
                facts = {}
                card = BeautifulSoup(f'<div class="price">{raw}</div>', 'lxml')
                self.assertEqual(html_search_price(card, shop, facts), wanted)
                if wanted:
                    self.assertEqual(facts, {'price_kind': 'on_order'})
                    rows = [OfferInput(i, 'SSD Samsung 870 Evo 1TB MZ-77E1T0BW', wanted,
                                       facts=facts) for i in range(3)]
                    self.assertFalse(featured_groups('samsung', rows))

    def test_preorder_in_title_cannot_win(self):
        rows = [OfferInput(1, 'Спящие королевы (под заказ)', 25)]
        self.assertFalse(featured_groups('Спящие королевы', rows))

    def test_same_id_cannot_override_different_or_missing_revision(self):
        from itertools import permutations
        title = 'Nothing Phone 3a 8/256 black'
        for extra in [' ревизия B', '']:
            rows = [OfferInput(i, title + suffix, i+1, facts={'gtin': '4006381333931'})
                    for i, suffix in enumerate([' ревизия A', ' ревизия A', extra])]
            for batch in permutations(rows):
                self.assertFalse(any(g.offers_count > 1 for g in featured_groups('nothing', batch)))

    def test_toptech_page_boundaries_and_partial_failure(self):
        from unittest.mock import patch
        import requests
        from parsers import SHOP_PARSERS

        def page(ids):
            return {'total': 4, 'products': [
                {'title': f'Xiaomi {k}', 'id': k, 'price': 100, 'slug': str(k)} for k in ids]}

        for pages, count, partial in [([page([1, 2]), page([3, 4])], 4, False),
                                      ([page([1, 2]), page([1, 2])], 2, True),
                                      ([page([1, 2]), requests.Timeout()], 2, True)]:
            with patch('parsers.electronics.pars_toptech.get_json', side_effect=pages) as get, \
                    patch('parsers.offers.save_products', side_effect=list):
                rows = SHOP_PARSERS['toptech']('Xiaomi')
                self.assertEqual(len(rows), count)
                self.assertEqual(get.call_args.kwargs['params']['offset'], 2)
                self.assertEqual(getattr(rows, 'incomplete', False), partial)

    def test_typo_before_normalization(self):
        from grouping.search import title_matches
        for query, correct, wrong in [
            ('краска беая', 'Краска белая', 'Краска синяя'),
            ('кукла бабри', 'Кукла Barbie', 'Кукла Братц'),
            ('caon', 'Canon EOS R6', 'CanonX EOS R6'),
            ('монтор 27', 'Монитор AOC 27B36X', 'Монитор AOC 24B36X'),
            ('телеивзор 55', 'Телевизор Haier H55K85GUX', 'Телевизор Haier H65K85GUX'),
        ]:
            with self.subTest(query=query):
                self.assertTrue(title_matches(query, correct))
                self.assertFalse(title_matches(query, wrong))
                self.assertFalse(title_matches(query, correct, inaccuracy=0))
                self.assertFalse(title_matches(query, correct, fuzzy=False))

    def test_explicit_feed_context_not_raw_substrings(self):
        from unittest.mock import patch
        from parsers.offers import Offer, save_offers
        for query, name, facts, expected in [
            ('часы casio', 'CASIO G-SHOCK GBA-800-1A', {'category': 'Часы'}, True),
            ('bosch hbg536eb4', 'Духовой шкаф HBG536EB4', {'brand': 'Bosch'}, True),
            ('фен dyson', 'Dyson HD16 Supersonic', {'category': 'Фены'}, True),
            ('фен dyson', 'Фильтр для Dyson HD16', {'category': 'Фены'}, False),
            ('часы casio', 'CASIO G-SHOCK GBA-800-1A', {}, False),
            ('bosch hbg536eb4', 'Духовой шкаф HBG536EB4', {'brand': 'Gorenje'}, False),
        ]:
            with self.subTest(query=query, name=name), patch('parsers.offers.save_products', side_effect=list):
                offer = Offer(name, 100, '/product', facts=facts)
                self.assertEqual(bool(save_offers('test', 'https://example.org', query, [offer], True, 10)), expected)
                self.assertFalse(save_offers('test', 'https://example.org', query, [offer], False, 0))

    def test_life_reaches_thirteenth_card_and_keeps_good_results(self):
        from unittest.mock import patch
        import requests
        from parsers.electronics import pars_life
        def page(url, **kw):
            if 'smartsearch' in url:
                yield {'type': 'SmartSearchResult', 'sections': [{'name': 'devices', 'items': [
                    {'name': f'Samsung Galaxy A{i}', 'url': f'/phone/{i}'} for i in range(15)]}]}
            elif url.endswith('/4'):
                raise requests.Timeout()
            else:
                yield {'type': 'CatalogProductDetails', 'prices': [
                    {'active': True, 'type': 'hybrid', 'priceWithDiscount': 30},
                    {'active': True, 'type': 'otp', 'priceWithDiscount': 400}]}
        with patch.object(pars_life, 'life_page_items', page), patch('parsers.offers.save_products', side_effect=list):
            rows = pars_life.parse_life('samsung')
        self.assertEqual(len(rows), 14)
        self.assertTrue(rows.incomplete)
        self.assertEqual(rows[-1]['title'], 'Samsung Galaxy A14')
        self.assertEqual({row['price'] for row in rows}, {'400'})

    def test_variant_and_confirmed_sofa_type(self):
        from unittest.mock import patch
        from parsers.furniture import pars_vsedivany as sofas
        from parsers.offers import save_offers
        variant = dict(price=1234, priceFrom=False, inStock=True, fabricName='Велюр', colorName='Синий')
        sofa = dict(id=1, name='ZE-EM 274 синий', category={'name': 'Диваны'},
                    sofaType='Угловой', mechanism='Дельфин', path='/sofa', modifications=[variant])
        module = dict(sofa, id=2, path='/module', name='Модуль Фаворит', sofaType=None)
        with patch.object(sofas, '_catalog_expires', 0), patch.object(sofas, '_catalog', ()), \
                patch.object(sofas, 'get_json', return_value=[sofa, module]), \
                patch('parsers.offers.save_products', side_effect=list):
            offers = sofas.load_catalog('https://example.org')
            result = save_offers('example', 'https://example.org', 'диван', offers, True, 10)
            self.assertEqual([r['title'] for r in result], [sofa['name']])
            self.assertEqual(result[0]['facts']['attributes']['mechanism'], 'Дельфин')
            self.assertNotEqual(result[0]['facts'].get('price_kind'), 'from')

    def test_area_price_retains_sales_unit(self):
        from unittest.mock import patch
        from parsers import SHOP_PARSERS
        html = ''.join(f'<div class="figure-grid"><div class="zag2"><a href="/{i}">Забор {i}</a></div>'
                       f'<div class="price"><span>{p}</span></div></div>' for i, p in enumerate([
                           'от 110,00 р/за секцию', 'Цена: 10 руб./м2', '0 руб./шт', '15 руб./мес']))
        with patch('requests.get') as get, patch('parsers.offers.save_products', side_effect=list):
            get.return_value.content = html.encode()
            rows = SHOP_PARSERS['areada']('забор')
        self.assertEqual([(r['price'], r.get('facts')) for r in rows], [
            ('110.00', {'price_kind': 'from', 'sell_unit': 'секция'}),
            ('10', {'sell_unit': 'м²'})])

    def test_1k_stable_product_ids_and_invalid_prices(self):
        from unittest.mock import patch
        from parsers.general_stores import pars_1k
        html = ''.join(f'<div class="prod prod--toggle"><a class="prod__link" '
                       f'href="https://phone.1k.by/mobile/{i}">Samsung Galaxy A{i}</a>'
                       f'<span class="money__val">{p}</span></div>' for i,p in enumerate([
                           '234,00', '678,00', '—', '0,00', 'Уточняйте']))
        with patch.object(pars_1k, 'get_soup', return_value=BeautifulSoup(html, 'lxml')), \
                patch.object(pars_1k, 'save_products', side_effect=list):
            a, b = [pars_1k.parse_1k(q) for q in ['samsung', 'galaxy']]
        self.assertEqual(len(a), 2)
        self.assertEqual(len({r['shop_product_id'] for r in a}), 2)
        self.assertEqual([r['shop_product_id'] for r in a], [r['shop_product_id'] for r in b])

    def test_life_slow_product_does_not_block_next_free_slot(self):
        from threading import Event
        from unittest.mock import patch
        from parsers.electronics import pars_life
        from parsers.offers import Offer
        fifth_started = Event()

        def price(base, row):
            if row['url'] == '/0' and not fifth_started.wait(timeout=1):
                return False
            if row['url'] == '/4':
                fifth_started.set()
            return Offer(row['name'], 210, row['url'])

        payload = [{'type': 'SmartSearchResult', 'sections': [{'name': 'devices', 'items': [
            {'name': f'Samsung {i}', 'url': f'/{i}'} for i in range(5)]}]}]
        with patch.object(pars_life, 'life_page_items', return_value=payload), \
                patch.object(pars_life, 'life_full_price', price), patch('parsers.offers.save_products', side_effect=list):
            rows = pars_life.parse_life('samsung')
        self.assertEqual([r['title'] for r in rows], [f'Samsung {i}' for i in range(5)])

    def test_rental_and_minimum_purchase(self):
        from grouping.search import title_matches
        from grouping.best_offer import matches_query
        for title in ['Электропила Makita UC 4551 (Аренда)', 'Прокат электропил Makita']:
            self.assertFalse(title_matches('makita', title))
            self.assertFalse(matches_query('makita', OfferInput(1, title, 30)))
        self.assertTrue(title_matches('аренда makita', 'Аренда пилы Makita'))
        self.assertTrue(title_matches('makita', 'Электропила Makita UC 4551'))
        self.assertTrue(title_matches('книга', 'Книга Аренда транспорта'))
        wire = 'Провод ПуВ-1х0,75 бел (отгружаем не менее 50 метров)'
        self.assertTrue(title_matches('провод', wire))
        self.assertFalse(matches_query('провод', OfferInput(1, wire, 1)))

    def test_sila_reference_with_slash_in_path(self):
        from parsers.general_stores import pars_silaby
        from unittest.mock import patch
        with patch.object(pars_silaby.requests, 'get') as get, patch.object(pars_silaby, 'save_products', list):
            get.return_value.text = ''.join(f'<div class="tov_prew_search"><a href="/{ref}">'
                f'<img alt="Пылесос SAMSUNG VCC8835V37/{ref}"></a><div class="price">325.00 р</div></div>'
                for ref in ('XEV','RU'))
            rows = pars_silaby.parse_silaby('VCC8835V37/XEV')
            self.assertEqual(get.call_args.args[0], 'https://sila.by/search/VCC8835V37')
            self.assertEqual([r['title'] for r in rows], ['Пылесос SAMSUNG VCC8835V37/XEV'])

    def test_zmf_single_result_uses_canonical_redirect(self):
        from unittest.mock import patch
        from parsers.furniture import pars_zmfshop as zmf
        url = 'https://zmfshop.by/catalog/krovati/%d0%bc%d0%b8%d1%8f/'
        with patch('requests.request') as get, patch('parsers.offers.save_products', list), \
                patch('urllib.request.OpenerDirector.open') as target:
            get.return_value.status_code = 302
            get.return_value.headers = {'Location': url}
            get.return_value.url = zmf.SEARCH.url
            get.return_value.content = b''
            target.return_value.__enter__.return_value.read.return_value = (
                '<h1>Кровать Мия</h1><div class="summary"><div class="price">'
                '<del><span class="amount">500 BYN</span></del><ins><span class="amount">400 BYN</span>'
                '</ins></div></div>'.encode())
            rows = zmf.parse_zmfshop('Мия')
            self.assertFalse(get.call_args.kwargs.get('allow_redirects', True))
            self.assertEqual(target.call_args.args[0].full_url, url)
            self.assertEqual([(r['price'], r['product_url']) for r in rows], [('400',url)])
            get.return_value.headers['Location'] = 'https://other.invalid/catalog/item'
            with self.assertRaises(ValueError):
                zmf.parse_zmfshop('Мия')
            self.assertEqual(target.call_count, 1)

    def test_strict_site_collapse_requires_variant_evidence(self):
        def grouped(title, facts=None, missing_last=False):
            rows = [OfferInput(i, title, 30-i, facts=None if i == 3 and missing_last else facts)
                    for i in [3, 1, 2]]
            return [g.offers_count for g in featured_groups(title.split()[0], rows, strict_variants=True)
                    if g.offers_count > 1]
        for title in ('Apple iPhone 17 Pro 256GB Deep Blue', 'Nothing Phone 3a 8/256 black',
                      'Samsung Galaxy S25 SM-S931B 12/128GB голубой',
                      'Планшет Samsung Galaxy Tab S10 Lite Wi-Fi SM-X400 8GB/256GB серый',
                      'Проектор Samsung The Premiere LSP7T'):
            self.assertEqual(grouped(title), [])
            variant = {'gtin':'4006381333931'}
            self.assertEqual(grouped(title, variant), [3])
            self.assertEqual(grouped(title, variant, missing_last=True), [])
        self.assertEqual(grouped('Apple iPhone 16e Global 8/128 ГБ eSIM черный'), [3])
        self.assertEqual(grouped('Apple iPhone 16 128GB Black MYE73HN/A'), [3])
        self.assertEqual(grouped('Samsung Galaxy S25 12/128GB голубой EU'), [])
        self.assertEqual(grouped('Samsung Galaxy S25 12/128GB голубой EU Dual-SIM'), [3])

    def test_lot_and_clearance_prices(self):
        from parsers.core import html_search_products
        from parsers import SHOP_PARSERS
        from grouping.best_offer import matches_query
        for shop, html in [
                ('naskidke', '<div class="product"><div class="product-desc">'
                 '<div class="product-title"><a href="/item">Kitfort KT-5325</a></div>'
                 '<div class="product-price"><strong>200 BYN</strong></div>Тестовая цена</div></div>'),
                ('btbu', '<div class="fm-module-item"><div class="fm-module-title">'
                 '<a href="/item">Kitfort KT-5325</a></div><b class="fm-module-price-new">320 р.</b></div>')]:
            config = SHOP_PARSERS[shop].args[1]
            rows = html_search_products(shop, config, 'kitfort', BeautifulSoup(html, 'lxml'),config.url,True,10)
            if shop == 'naskidke':
                self.assertEqual(rows, [])
            else:
                self.assertEqual(len(rows), 1)
                self.assertFalse(matches_query('kitfort', OfferInput(1, rows[0]['title'],320,facts=rows[0]['facts'])))

    def test_static_catalog_is_reused_and_block_ids_are_distinct(self):
        from unittest.mock import patch
        from parsers.games import pars_7meeples as seven
        html = '<div id="allrecords">' + ''.join(
            f'<div id="rec{i}"><div class="js-product" data-product-lid="42">'
            f'<div class="js-product-name">{title}</div><div class="js-product-price">44</div></div></div>'
            for i,title in enumerate(['Игра Котята', 'Игра Котята 18+'], 1)) + '</div>'
        with patch.object(seven.requests, 'get') as get, patch.object(seven, 'save_products', list), \
                patch.object(seven, '_catalog', (), create=True), patch.object(seven,'_expires',0,create=True):
            get.return_value.content = html.encode()
            a = seven.parse_7meeples('Котята')
            b = seven.parse_7meeples('Котята 18+')
        self.assertEqual(len(a), 2)
        self.assertEqual(len(b), 1)
        self.assertEqual(len({r['shop_product_id'] for r in a}), 2)
        self.assertEqual(get.call_count, 1)
