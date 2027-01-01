"""Cross-check previous human sets, actual real API results, browser and summary counts."""
from collections import defaultdict, Counter
import csv, gzip, json, statistics
from pathlib import Path
from corpus import OUT, read, write

dest=Path(__file__).parent
approved=defaultdict(set)
items={}
with gzip.open(OUT/'membership.csv.gz','rt',encoding='utf-8-sig') as f:
    for x in csv.DictReader(f,delimiter=';'):
        n,i=int(x['q_id']),int(x['id'])
        items[n,i]=x
        if x['approved_group']:
            approved[n,x['approved_group']].add(i)
assert len(items)==18658 and len(approved)==85
approved[55,'EOS R7 Body']={17,63,90}
assert all('Canon EOS R7 Body' in items[55,i]['title'] for i in approved[55,'EOS R7 Body'])
api={}
for n,q,original,saved,resolved,groups,db_ms,api_ms,featured in read('api-final',dest):
    assert original==saved==resolved
    api[int(n)]=json.loads(featured)
assert len(api)==1074
for n,q,featured in read('final-groups',dest):
    assert api[int(n)]==json.loads(featured)
actual={(n,frozenset(group)):group[0] for n,groups in api.items() for group in groups if len(group)>1}
assert set(actual)=={(n,frozenset(ids)) for (n,key),ids in approved.items()}
rows=[]
for (n,key),ids in approved.items():
    i=actual[n,frozenset(ids)]
    best=items[n,i]
    assert len(ids)>=3 and float(best['price'])==min(float(items[n,j]['price']) for j in ids)
    rows.append([n,key,best['query'],sorted(ids),len(ids),i,best['price'],best['title']])
write('confirmed.csv','q_id source query ids size cheapest_id price title',rows,dest)

browser=[]
for name, count in [('browser',11), ('browser-extra',4), ('browser-model',1), ('browser-santime',1)]:
    group=list(map(json.loads,(dest/(name+'.jsonl')).read_text().splitlines()))
    assert len(group)==count
    for x in group:
        assert x['api']==x['dom'] and x['equal'] and x['catalog']==240
        assert not any(x[k] for k in ['inversions','errors','overflow','unresolved'])
        if x['shops']==['poolstore']:
            assert x['prices']=={'priceCheckStock':2} and x['best'] is None
    browser.extend(group)
summary=dict(approved=len(approved),members=sum(r[4] for r in rows),
             browser=len(browser),cards=sum(x['dom'] for x in browser),
             partial=sum(bool(x['failed']) for x in browser),
             sorted=sum(x['sorted'] for x in browser))
for key in ['api-start1','api-start2','api-new1','api-new2','api-final']:
    r=list(read(key,dest))
    assert len(r)==1074
    summary[key]={label:round(sum(float(s[i]) for s in r)/1000,3) for i,label in [(6,'db_s'),(7,'api_s')]}
for tag in ['start','new']:
    perf=[r for r in read('speed',dest) if r[1]==tag]
    assert len(perf)==5
    summary[tag]={label:statistics.median(float(s[i]) for s in perf) for i,label in [(4,'filter_s'),(5,'group_s'),(6,'total_s')]}
for tag,folder in [('before',dest.parent/'search-continuation'),('after',dest)]:
    counts=json.loads((folder/'final.json').read_text())['snapshot']
    summary[tag]=dict(**counts,precision=counts['TP']/(counts['TP']+counts['FP']),recall=counts['TP']/(counts['TP']+counts['FN']))
for name,size in [('misses',33),('editions',28),('leaders',8),('expanded-delta',40)]:
    assert len(list(read(name,dest)))==size
for tag in ['pool-final','storefront','santime']:
    with gzip.open(dest/(tag+'.jsonl.gz'),'rt') as f:
        samples=list(map(json.loads,f))
    summary[tag]=dict(requests=len(samples),elapsed=sum(x['seconds'] for x in samples),errors=sum('error' in x for x in samples))
    if tag=='pool-final':
        assert len(samples)==3 and all(len(x['items'])==2 and all(r[2:]==['check_stock',False] for r in x['items']) for x in samples)
print(summary)
(dest/'verification.json').write_text(json.dumps(summary,indent=2)+'\n')
