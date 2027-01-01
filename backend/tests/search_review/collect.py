"""Measure real adapter calls on a private test database, without recording headers or credentials."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import json
import os
import re
import sys
import threading
import time
from urllib.parse import urlsplit
import requests
from corpus import RAW, OUT, read, write

assert str(RAW / 'pgsocket') in os.environ['DATABASE_URL']
import database.db_config as db
db.init_db()
import parsers
from parsers import core

expanded = '--expanded' in sys.argv
folder = RAW / 'net' / ('expanded' if expanded else 'collection')
folder.mkdir(exist_ok=True)
state = threading.local()
original_send = requests.Session.send
original_price = core.html_search_price


def clean(text):
    return re.sub(r'☎.*|\+?375(?:[\s()-]*\d){9}|\S+@\S+', '[removed]', str(text))


def send(session, req, **kw):
    r = original_send(session, req, **kw)
    if hasattr(state, 'data'):
        state.data['network'].append([r.status_code, len(r.content), urlsplit(r.url).hostname])
    return r


def price(card, shop, facts=None):
    selectors = (shop.prices,) if isinstance(shop.prices, str) else shop.prices
    raw = [clean(x.get_text(' ', strip=True)) for s in selectors for x in card.select(s)]
    value = original_price(card, shop, facts)
    if hasattr(state, 'data'):
        state.data['prices'].append([len(state.data['checks']), raw, value, clean(card.get_text(' ', strip=True))])
    return value


def observe(fn):
    def check(q, title, *args, **kw):
        yes = fn(q, title, *args, **kw)
        if hasattr(state, 'data'):
            state.data['checks'].append([clean(title), yes, clean(kw.get('category', '')), clean(kw.get('extra', ''))])
        return yes
    return check


requests.Session.send = send
core.html_search_price = price
for module in list(sys.modules.values()):
    if getattr(module, '__name__', '').startswith('parsers.') and hasattr(module, 'matches_search'):
        module.matches_search = observe(module.matches_search)


def batch(shop):
    results = []
    for idx, q in enumerate(plan[shop]):
        path = folder / f'{shop}-{idx}.json.gz'
        if path.exists():
            with gzip.open(path, 'rt') as f:
                d = json.load(f)
            assert d['q'] == q
        else:
            d = state.data = dict(q=q, shop=shop, checks=[], network=[], prices=[], rows=[], error='')
            start = time.monotonic()
            try:
                rows = parsers.SHOP_PARSERS[shop](q, True, 10)
                if getattr(rows, 'incomplete', False):
                    d['error'] = 'partial'
                for r in rows:
                    d['rows'].append([r.id, clean(r.title), r.price, clean(r.product_url.split('?')[0]),
                                      bool(r.img_url), {k:v for k,v in (r.facts or {}).items() if k != 'destination'}])
            except Exception as exc:
                d['error'] = type(exc).__name__
            d['seconds'] = round(time.monotonic()-start, 3)
            with gzip.open(path.with_suffix('.tmp'), 'wt') as f:
                json.dump(d, f, ensure_ascii=False, default=str)
            path.with_suffix('.tmp').replace(path)
            time.sleep(1.3)
        results.append([shop, q, d['error'], len(d['checks']), sum(c[1] for c in d['checks']),
                        len(d['rows']), sum(r[4] for r in d['rows']), d['seconds'], str(d['network'])])
    return results


plan = defaultdict(list)
for s in 'brestonline kseon toptech zasvetom 7meeples laminado ergonomic istore life asusshop'.split():
    plan[s] = []
for n, q, s, *rest in read('sources'):
    if q.lower() not in ('samsung','iphone') and len(plan[s]) < 2:
        plan[s].append(q)
original_shops = {r[2] for r in read("sources")} & parsers.SHOP_PARSERS.keys()
for s in parsers.SHOP_PARSERS:
    if s not in original_shops:
        continue
    for q in ['iphone', 'samsung']:
        if len(plan[s]) < 2:
            plan[s].append(q)
with (OUT/'delta.csv').open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f, delimiter=';'):
        if r['query'] not in plan[r['shop']]:
            plan[r['shop']].append(r['query'])
for s, extra in dict(brestonline=['Bosch','холодильник'], toptech=['Samsung','телевизор'],
                     istore=['AirPods','MacBook'], ergonomic=['стол с регулировкой высоты'],
                     life=['iPhone 16'], **{'7meeples':['Спящие королевы']}).items():
    plan[s].extend(q for q in extra if q not in plan[s])
plan = {s: queries for s, queries in plan.items() if s in original_shops}
assert set(plan) == original_shops
if expanded:
    plan = defaultdict(list)
    for shop, query, origin in read('expanded-plan', OUT):
        if shop in parsers.SHOP_PARSERS:
            plan[shop].append(query)
print(len(plan), sum(map(len, plan.values())), flush=True)
with ThreadPoolExecutor(12 if expanded else 9) as pool:
    records = [row for rows in pool.map(batch, plan) for row in rows]
write('expanded.csv' if expanded else 'live.csv', 'shop query error checks passed saved images seconds http', records)
