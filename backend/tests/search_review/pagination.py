"""Recheck multi-page HTML listings against the database, saving only product fields."""
import sys
import os
import threading
from collections import defaultdict, Counter
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
import time
from corpus import RAW, read, write, OUT
from storefront import safe

assert str(RAW/'pgsocket') in os.environ['DATABASE_URL']
from parsers import core, SHOP_PARSERS
from database.db_config import init_db

revision = '--redirects' in sys.argv
name = 'pages-redirects' if revision else 'pages'
folder = RAW/'net'/name
folder.mkdir(exist_ok=True)
local = threading.local()
original = core.html_search_products


def capture(shop,cfg,q,soup,url,*args):
    fields = []
    for c in soup.select(cfg.cards):
        a = c if cfg.title_link==':scope' else c.select_one(cfg.title_link)
        if a:
            fields.append([safe(a.get_text(' ',strip=True)),urlsplit(a.get('href','')).path,
                           safe(c.get_text(' ',strip=True))])
    result = original(shop,cfg,q,soup,url,*args)
    local.pages.append([fields,[[safe(r['title']),r['price'],urlsplit(r['product_url']).path,
                                r['facts']] for r in result]])
    return result


def batch(shop):
    out=[]
    for i,(query,prior) in enumerate(plan[shop]):
        path=folder/f'{shop}-{i}.json.gz'
        if path.exists():
            d=json.load(gzip.open(path))
            assert d['query']==query
        else:
            t=time.monotonic()
            local.pages=[]
            d=dict(query=query,error='',pages=local.pages,saved=[])
            try:
                rows=SHOP_PARSERS[shop](query)
                d['saved']=[[r.id,safe(r.title),r.price,urlsplit(r.product_url).path] for r in rows]
                if getattr(rows,'incomplete',False):
                    d['error']='partial'
                assert len(rows)==len(set(r.id for r in rows))
            except core.requests.RequestException as error:
                d['error']=type(error).__name__
                if error.response is not None:
                    d['error']+=str(error.response.status_code)
            d['seconds']=round(time.monotonic()-t,3)
            with gzip.open(path.with_suffix('.tmp'),'wt') as f:
                json.dump(d,f,ensure_ascii=False,default=str)
            path.with_suffix('.tmp').replace(path)
            time.sleep(2)
        pages=d['pages']
        out.append([shop,query,prior,len(pages),len(pages[0][1]) if pages else 0,
                    sum(len(r) for _,r in pages),len(d['saved']),d['error'],d['seconds']])
        if d['error']:
            break
    return out


if __name__=='__main__':
    init_db()
    core.html_search_products=capture
    plan=defaultdict(list)
    selected = {r[0] for r in read('pager-links',OUT)} if revision else set()
    for s,q,_,error,_,_,found,_,pages in read('listings',OUT):
        if revision and s not in selected:
            continue
        if not error and any(v=='2' for k,v in json.loads(pages)):
            plan[s].append((q,found))
    with ThreadPoolExecutor(5) as pool:
        rows=[r for group in pool.map(batch,sorted(plan)) for r in group]
    write(name+'.csv','shop query previous pages first_page total saved error seconds',rows)
    print(len(plan),len(rows),sum(r[4] for r in rows),sum(r[6] for r in rows),Counter(r[-2] for r in rows))
