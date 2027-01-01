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
for tag,count in [('base',10),('final',15),('retry',4),('books',2),('radio',3)]:
    group=list(map(json.loads,(dest/('browser-'+tag+'.jsonl')).read_text().splitlines()))
    assert len(group)==count
    for x in group:
        assert x['api']==x['dom'] and x['equal'] and x['catalog']==240
        assert not any(x[k] for k in ['inversions','errors','overflow','unresolved'])
    browser.extend(group)
offline,recovery=map(json.loads,(dest/'offline.jsonl').read_text().splitlines())
assert offline['status']=='shopsFailed' and not offline['cards'] and recovery['cards']
summary=dict(approved=len(approved),members=len(rows) and sum(r[4] for r in rows),
             browser=len(browser),cards=sum(x['dom'] for x in browser),
             partial=sum(bool(x['failed']) for x in browser),offline_recovered=recovery['cards'],
             sorted=sum(x['sorted'] for x in browser),shop_runs=len(list(read('live-index',dest))))
for key in ['api-before','api-final']:
    r=list(read(key,dest))
    summary[key]={label:round(sum(float(s[i]) for s in r)/1000,3) for i,label in [(6,'db_s'),(7,'api_s')]}
cases=list(read('cases',dest))
summary['original']=dict(Counter(r[20] for r in cases))
summary['matched_FN_in_live']=dict(Counter(r[5] for r in cases if r[20]=='FN' and r[22] and r[21]!='before'))
summary['new_errors']=len(list(read('added',dest)))
summary['leaders_aligned']=sum(r[11]=='True' for r in read('leaders',dest))
for key in ['before','final']:
    counts=json.loads((dest/(key+'.json')).read_text())['snapshot']
    summary[key]=dict(precision=counts['TP']/(counts['TP']+counts['FP']),recall=counts['TP']/(counts['TP']+counts['FN']))
for tag in ['start','cycle7','final']:
    perf=[r for r in read('performance',dest) if r[0]==tag]
    summary[tag+'_seconds']=[statistics.median(float(r[i]) for r in perf) for i in (4,5,6)]
summary['tests']=int((dest/'tests.txt').read_text().split('Ran ')[1].split()[0])
summary['live_stores']=len({r[2] for r in read('live-index',dest)})
with (dest/'blind.csv').open(encoding='utf-8-sig') as f:
    summary['control_fuzzy_10']=next(r for r in csv.DictReader(f,delimiter=';') if r['fuzzy']=='True' and r['inaccuracy']=='10')
print(summary)
(dest/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
