"""Loopback API and private PostgreSQL. Do not retain URL parameters or personal details."""
import json,gzip,os,time,sys
from pathlib import Path
from urllib.parse import urlsplit
import requests
from corpus import snap,write
from grouping.api import product_offer
from grouping.best_offer import matches_query
assert '/tmp/buyresume' in os.environ['DATABASE_URL']
from database.db_config import SessionLocal,Product
dest=Path(__file__).parent
endpoint='http://127.0.0.1:'+os.environ['REVIEW_PORT']+'/search/'
cases={96:'musicshop',99:'nbparts',100:'netbox',108:'sigmafoto',173:'globalsound',
       199:'musicshop',223:'swisstime',400:'nbparts'}
plan=[(n,cases[n],d['q']) for n,d in snap() if n in cases]
plan.extend([(0,'nbparts','Lenovo A3300. Тач скрин'),(0,'nbparts','тачскрин для планшета Lenovo A5000'),
             (0,'nbparts','Lenovo A2107/A2207. Тач скрин 7"')])
results=[]
for n,shop,q in plan:
    t=time.monotonic()
    data=requests.get(endpoint,params={'query':q,'shops':shop},timeout=65).json()
    rows=data['items']
    duration=time.monotonic()-t
    refs=[{'id':i['id'],'revision':i['revision']} for i in rows]
    response=requests.post(endpoint+'group',json=dict(offers=refs,query=q,strict_variants=True),timeout=10).json()
    assert not response['unresolved_ids']
    groups=response['featured']
    leaders=[i for i in rows if i['matches_query']]
    expected=min((float(i['price']) for i in leaders),default=None)
    first=next((x for x in rows if groups and groups[0]['best_offer_id']==x['id']),None)
    if expected is not None:
        assert first and first['matches_query'] and float(first['price'])==expected
    elif first:
        assert groups[0]['offers_count']>=3
    with SessionLocal() as db:
        records={p.id:p for p in db.query(Product).filter(Product.id.in_([r['id'] for r in rows])).all()}
        evidence=[]
        for i in rows:
            p=records[i['id']]
            assert matches_query(q,product_offer(p))==i['matches_query']
            facts={k:v for k,v in (p.facts or {}).items() if k in ['category','catalog_role','brand','price_kind']}
            evidence.append([p.title,float(p.price),facts,urlsplit(p.product_url).path,i['matches_query']])
    with gzip.open(dest/(sys.argv[1]+'.jsonl.gz'),'at') as f:
        f.write(json.dumps([n,shop,q,evidence],ensure_ascii=False)+'\n')
    results.append([n,shop,q,len(rows),bool(data.get('failed_shops')),round(duration,3),len(groups),
                    len(leaders),expected,first['title'] if expected else None])
    print(results[-1],flush=True)
    write(sys.argv[1]+'.csv','q_id shop query offers partial seconds featured eligible price leader',results,dest)
    time.sleep(1)
