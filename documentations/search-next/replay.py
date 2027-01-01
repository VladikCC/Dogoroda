"""Run from repo root with backend and backend/tests/search_review on PYTHONPATH."""
import csv
import gzip
import json
from collections import Counter
from pathlib import Path
from random import Random
import sys
from corpus import OUT, RAW, snap, read, write
from modes import control
from grouping.best_offer import featured_groups, matches_query
from grouping.models import OfferInput
from grouping.search import title_matches

dest = Path(__file__).parent
def table(name):
    with gzip.open(OUT/name,'rt',encoding='utf-8-sig') as f:
        yield from csv.DictReader(f,delimiter=';')

def score(y,p):
    return ('T' if y==p else 'F')+('P' if p else 'N')

def run(tag):
    labels={(int(r['q_id']),int(r['signed_id'])):r for r in table('reviewed.csv.gz')}
    prior={int(r[0]):json.loads(r[-1]) for r in read('replay',OUT)}
    counts=Counter()
    winners=Counter()
    groups=Counter()
    changed=[]
    details=[]
    leaders=[]
    trials=[]
    for n,d in snap():
        q=d['q']
        for i,(shop,t,c,e,_) in enumerate(d['checks'],1):
            r=labels[n,i]
            p=title_matches(q,t,category=c,extra=e)
            key=score(r['show']=='True',p) if r['show'] else '?'
            counts[key]+=1
            if key.startswith('F') or key=='?' or p!=(r['after']=='True'):
                details.append([n,i,q,shop,t,c,json.dumps(e,ensure_ascii=False),r['show'],r['after'],p,key])
        offers=[OfferInput(**o) for o in d['offers']]
        def grouped(rows, strict=True):
            return [[g.best_offer_id,*g.other_offer_ids] for g in featured_groups(q,rows,strict_variants=strict)]
        actual=grouped(offers)
        sets=lambda xs:{frozenset(g) for g in xs if len(g)>1}
        groups.update(total=len(sets(actual)),missing=len(sets(prior[n])-sets(actual)),added=len(sets(actual)-sets(prior[n])))
        if sets(actual)!=sets(prior[n]):changed.append(n)
        if 'full' in sys.argv:
            mixed=offers.copy()
            Random(n).shuffle(mixed)
            assert actual==grouped(mixed)==grouped(offers[::-1])
            groups.update(legacy=len(sets(grouped(offers,False))))
        allowed=sorted((o for o in offers if matches_query(q,o)),key=lambda o:(o.price,o.shop,o.url,o.id))
        winner=allowed[0] if allowed else None
        if winner: assert actual[0][0]==winner.id
        r=labels[n,-winner.id] if winner else {}
        winners[r.get('best_by_meaning','none')]+=1
        leaders.append([n,q,winner and winner.id,winner and winner.price,r.get('best_by_meaning'),r.get('title'),r.get('shop'),r.get('class')])
        ids=[i for g in actual for i in g]
        assert len(set(ids))==len(ids)
        assert all(len(g)!=2 and offers[g[0]-1].price==min(offers[i-1].price for i in g) for g in actual)
        trials.append([n,q,json.dumps(actual)])
    print(counts,winners,groups,changed)
    write(tag+'-decisions.csv','q_id signed_id query shop title category extra expected prior actual result',details,dest)
    write(tag+'-leaders.csv','q_id query id price eligible_by_meaning title shop class',leaders,dest)
    write(tag+'-groups.csv','q_id query featured',trials,dest)
    old=Counter(score(y,title_matches(q,t)) for i,q,t,y,_ in control())
    examples=json.loads((RAW/'work/new.json').read_text())[1]
    misses=Counter((k,score(y,title_matches(s,t))) for k,q,s,t,y,shop,_ in examples)
    print(old,misses)
    (dest/(tag+'.json')).write_text(json.dumps(dict(snapshot=counts,leaders=winners,groups=groups,
        changed_groups=changed,control=old,examples={str(k):v for k,v in misses.items()}),indent=2))

if __name__=='__main__':
    run(sys.argv[1])
