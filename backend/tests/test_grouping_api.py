import asyncio
import json
import unittest
from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import main
from database import db_config as db


async def api(method, path, body=None, query=b''):
    messages = []

    async def receive():
        return {'type': 'http.request', 'body': json.dumps(body).encode()}

    async def send(message):
        messages.append(message)

    await main.app(dict(type='http', http_version='1.1', scheme='http', path=path, method=method,
                        query_string=query, headers=[(b'content-type', b'application/json')]),
                   receive, send)
    return messages[0]['status'], json.loads(messages[-1]['body'])


class GroupApiTest(unittest.TestCase):
    def test_initial_and_grouped_eligibility_use_the_same_catalog_context(self):
        rows = [dict(shop_product_id=str(i), product_url='https://test/' + path,
                     title='Yamaha ABC', price=10 + i, shop_name=shop)
                for i, (shop, path) in enumerate([('btbu', 'outlet/1'),
                                                  ('example', 'accessories/2'),
                                                  ('example', 'pianos/3')])]
        with patch.dict(main.SHOP_PARSERS, {'example': lambda *args: db.save_products(rows)}):
            code, data = asyncio.run(api('GET', '/search/', query=b'query=yamaha&shops=example'))
        self.assertEqual(code, 200)
        refs = [{k: row[k] for k in ('id', 'revision')} for row in data['items']]
        status, grouped = asyncio.run(api('POST', '/search/group', {
            'query': 'yamaha', 'strict_variants': True, 'offers': refs}))
        self.assertEqual(status, 200)
        expected = next(r['id'] for r in data['items'] if r['url'].endswith('/pianos/3'))
        self.assertEqual([r['id'] for r in data['items'] if r['matches_query']], [expected])
        self.assertEqual(grouped['featured'][0]['best_offer_id'], expected)

    def setUp(self):
        engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={'check_same_thread': False})
        self.addCleanup(engine.dispose)
        db.Base.metadata.create_all(engine)
        for module in (db, main):
            local = patch.object(module, 'SessionLocal', sessionmaker(bind=engine))
            local.start()
            self.addCleanup(local.stop)

    def post(self, refs, code=200):
        with patch("requests.Session.request", side_effect=AssertionError('unexpected network')):
            status, data = asyncio.run(api("POST", "/search/group", {"offers": refs}))
        self.assertEqual(status, code)
        return data

    def test_scoped_group_and_stale(self):
        rows = [dict(shop_product_id=str(i), product_url=f'https://test/{i}', title="LEGO Technic 42197",
                     price=100-i, shop_name="example") for i in range(3)]
        db.save_products(rows)
        with patch.dict(main.SHOP_PARSERS, {'example': lambda *args: db.save_products(rows[:2])}):
            code, data = asyncio.run(api('GET', '/search/', query=b'query=lego&shops=example'))
        self.assertEqual(code, 200)
        refs = [{k: row[k] for k in ('id', 'revision')} for row in data['items']]
        db.save_products(rows)
        self.assertEqual(self.post(refs), {'groups': [
            {'best_offer_id': 2, 'other_offer_ids': [1], 'offers_count': 2}], 'unresolved_ids': []})
        for change in (dict(price=10), dict(title='Toy'), dict(shop_name='other'), dict(facts={'brand': 'A'})):
            db.save_products([{**rows[1], **change}])
            data = self.post(refs + [{'id': 42, 'revision': '0'*32}])
            self.assertEqual(data['unresolved_ids'], [2, 42])
            self.assertEqual(data['groups'][0]['best_offer_id'], 1)

    def test_only_exact_matches_compete_for_best_offer(self):
        titles = ['Чехол для Nothing Phone 3a', 'Nothing Phone 3a Lite 8/128',
                  'Nothing Phone 3a 8/128 White', 'Nothing Phone (3a) 8/128 Белый',
                  'Nothing Phone 3a 12/256 Black', 'Nothing Phone 3a 12/256 Black']
        rows = [dict(shop_product_id=str(i), product_url=f'https://test/{i}', title=title,
                     price=100 + i, shop_name='test') for i, title in enumerate(titles)]
        with patch.dict(main.SHOP_PARSERS, {'test': lambda *args: db.save_products(rows)}):
            code, data = asyncio.run(api('GET', '/search/', query=b'query=nothing+phone+3a&shops=test'))
        self.assertEqual(code, 200)
        self.assertEqual(len(data['items']), 6)
        refs = [{k: row[k] for k in ('id', 'revision')} for row in data['items'] if row['matches_query']]
        self.assertEqual([r['id'] for r in refs], [3, 4, 5, 6])
        self.assertEqual(self.post(refs)['groups'][0],
                         {'best_offer_id': 3, 'other_offer_ids': [4], 'offers_count': 2})

    def test_featured_from_current_revisions_only(self):
        titles = ['Nothing Phone (3a) 12/256GB', 'Nothing Phone (3a) 12GB/256GB Белый',
                  'Nothing Phone (3a) Pro 12/256GB'] + ['Nothing Phone 3a Lite 8/128 Black'] * 3
        rows = [dict(shop_product_id=str(i), product_url=f'https://test/{i}', title=title,
                     price=price, shop_name='test') for i, (title, price) in
                enumerate(zip(titles, [1000, 1650, 1160, 799, 850, 880]))]
        rows[0]['facts'] = {'price_kind': 'catalog_min'}
        products = db.save_products(rows)
        refs = [dict(id=p.id, revision=main.offer_revision(p)) for p in products]
        def featured():
            with patch('requests.Session.request', side_effect=AssertionError('unexpected network')):
                code, data = asyncio.run(api('POST', '/search/group', {
                    'query': 'nothing phone 3a 12/256', 'offers': refs}))
            self.assertEqual(code, 200)
            return data
        self.assertEqual(featured()['featured'], [
            {'best_offer_id': 1, 'other_offer_ids': [], 'offers_count': 1},
            {'best_offer_id': 4, 'other_offer_ids': [5, 6], 'offers_count': 3}])
        db.save_products([{**rows[-1], 'price': 900}])
        result = featured()
        self.assertEqual(result['unresolved_ids'], [6])
        self.assertEqual([g['best_offer_id'] for g in result['featured']], [1])

    def test_limits(self):
        self.assertEqual(self.post([]), {'groups': [], 'unresolved_ids': []})
        valid = {'id': 1, 'revision': '0' * 32}
        for item in ({'id': -1}, {'id': True}, {'id': '1'}, {'revision': 'oops'}, {'title': 'spoofed'}):
            self.post([{**valid, **item}], 422)
        self.post([valid, valid], 422)
        many = [dict(valid, id=i+1) for i in range(10000)]
        self.assertEqual(len(self.post(many)['unresolved_ids']), 10000)
        self.post(many + [valid], 422)

    def test_partial_luch_and_empty_alltoys(self):
        from requests import Response
        response = Response()
        response.status_code = 500
        response._content = ("""<meta charset="utf-8"><div class="catalog-list"><div class="grid">
            <div class="item" data-ga4-product='{"currency":"BYN","item":{"item_name":"Часы Луч","price":150}}'>
            <a class="block__link" href="/watch/"></a></div>
            <div class="item" data-ga4-product='{"currency":"BYN","item":{"item_name":"Часы 2"}}'>
            <a class="block__link" href="/bad/"></a></div></div></div>""").encode()
        with patch('requests.get', return_value=response), patch('parsers.kids.pars_alltoys.get_json', return_value=[]):
            result = main.find_stuff('часы', 'luch-alltoys', True, 10)
            self.assertEqual(result.failed_shops, ['luch'])
            self.assertEqual([(i.title, i.price) for i in result.items], [('Часы Луч', 150)])
            response._content = b'<h1>Server error</h1>'
            with self.assertLogs(level='ERROR'):
                result = main.find_stuff('часы', 'luch', True, 10)
            self.assertEqual(result.items, [])
            self.assertEqual(result.failed_shops, ['luch'])
