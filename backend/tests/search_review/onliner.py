"""Preserve allowlisted product information for real Onliner pagination comparisons."""
import gzip
import json
import os
import time
from urllib.parse import urlsplit
from corpus import RAW, write

assert str(RAW/'pgsocket') in os.environ['DATABASE_URL']
from parsers.marketplaces import pars_onliner as source

fetch = source.requests.get


def record(*args, **kwargs):
    response = fetch(*args, **kwargs)
    data = response.json()
    products = []
    for row in data['products']:
        entry = {k: row.get(k) for k in ('id', 'extended_name', 'full_name', 'name',
                                          'color_code', 'description', 'status')}
        entry.update(price=(row.get('prices') or {}).get('price_min'),
                     schema=(row.get('schema') or {}).get('name'),
                     manufacturer=(row.get('manufacturer') or {}).get('name'),
                     path=urlsplit(row.get('html_url') or '').path,
                     image=urlsplit((row.get('images') or {}).get('header') or '').path)
        products.append(entry)
    pages.append(dict(params=kwargs['params'], page=data['page'], total=data['total'], products=products))
    return response


source.requests.get = record
results = []
for number, query in enumerate(['чехол iphone 16', 'sony wh-1000xm5', 'Samsung Galaxy S26 FE', 'iphone 16', 'samsung']):
    path = RAW / 'net' / f'onliner-pages-{number}.json.gz'
    if not path.exists():
        pages = []
        start = time.monotonic()
        rows = source.parse_onliner(query)
        saved = [[row.id, row.title, row.price, urlsplit(row.product_url).path, row.facts] for row in rows]
        with gzip.open(path, 'wt') as f:
            json.dump([query, pages, saved, getattr(rows, 'incomplete', False), round(time.monotonic()-start, 3)],
                      f, ensure_ascii=False, default=str)
        time.sleep(1)
    with gzip.open(path, 'rt') as f:
        name, pages, saved, partial, elapsed = json.load(f)
    assert name == query and len(set(row[0] for row in saved)) == len(saved)
    links = {p['path'] for p in pages[0]['products']}
    results.append([query, pages[0]['total'], len(pages), len({p['path'] for d in pages for p in d['products']}),
                    sum(row[3] in links for row in saved), len(saved), int(partial), elapsed])
    print(results[-1], flush=True)
write('onliner.csv', 'query declared calls unique_paths saved_from_preview saved partial seconds', results)
