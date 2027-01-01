"""Recheck WooCommerce endpoints, recording only catalog evidence."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextvars import ContextVar
import gzip
import json
import os
import time
from urllib.parse import urlsplit
from corpus import ROOT, OUT, RAW, write, read

assert str(RAW/'pgsocket') in os.environ['DATABASE_URL']
from parsers import SHOP_PARSERS, offers

folder=RAW/'net'/'woo'
folder.mkdir(exist_ok=True)
plan=defaultdict(list)
stores={f.stem[5:] for f in (ROOT/'backend/parsers').glob('*/pars_*.py') if 'woo_offers' in f.read_text()}
for s,q,err,checks,_,saved,*_ in read('live',OUT):
    if s in stores and len(plan[s])<2:
        plan[s].append((q,int(saved)))
plan['100nout'].append(('iphone',None))
plan['ergonomic'].append(('Bubago',None))
plan['audiohifi'].append(('Focal',None))
assert len(plan)==21

original=offers.get_json
observed=ContextVar('observed')
def capture(*args,**kwargs):
    rows=original(*args,**kwargs)
    pages=kwargs.get('pagination',{}).get('pages')
    clean=[]
    for row in rows:
        record={k:row.get(k) for k in ('id','name','prices','is_in_stock','is_on_backorder')}
        record.update(url=urlsplit(row.get('permalink','')).path,categories=offers.names(row.get('categories')),
                      brands=offers.names(row.get('brands')),images=len(row.get('images') or []),
                      variations=len(row.get('variations') or []))
        clean.append(record)
    observed.get().append([pages,clean])
    return rows
offers.get_json=capture


def collect(s):
    out=[]
    for j,(q,count) in enumerate(plan[s]):
        path=folder/f'{s}-{j}.json.gz'
        if not path.exists():
            pages=[]
            observed.set(pages)
            started=time.monotonic()
            saved=[]
            status=''
            try:
                rows=SHOP_PARSERS[s](q)
                if getattr(rows,'incomplete',False):
                    status='partial'
                saved=[[p.id,p.title,str(p.price),urlsplit(p.product_url).path,p.facts] for p in rows]
            except Exception as e:
                status=type(e).__name__
            elapsed=round(time.monotonic()-started,3)
            with gzip.open(path,'wt') as f:
                json.dump((q,pages,saved,status,elapsed),f,ensure_ascii=False)
            time.sleep(2)
        with gzip.open(path,'rt') as f:
            name,pages,saved,status,elapsed=json.load(f)
        assert q==name
        out.append([s,q,count,status,len(pages),pages[0][0] if pages else '',sum(len(p[1]) for p in pages),
                    len(saved),len({p[0] for p in saved}),elapsed])
    print(s,[(r[3],r[4],r[5],r[7]) for r in out],flush=True)
    return out


if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:
        result=sum(pool.map(collect,sorted(plan)),[])
    write('woo.csv','shop query prior_saved status pages total_pages source saved distinct seconds',result)
