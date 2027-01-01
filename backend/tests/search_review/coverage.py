"""Combine independent membership evidence, measure actual partitions and highlight decisions."""
import json
import csv
import gzip
from collections import Counter, defaultdict
from desk import indices
from corpus import OUT, RAW, write, read, snap
from sku import candidates
from grouping.models import OfferInput
from grouping.best_offer import matches_query


def gold():
    sets = defaultdict(dict)
    seen = defaultdict(list)
    for i,n,q,t,ids,p,approved,*_,reason in read('identity',OUT):
        group = frozenset(json.loads(ids))
        for oid in group:
            seen[int(n),oid].append('original-'+i)
        if approved=='True':
            if i=='276':
                group = group - {2}  # explicit pack_count only for this one item
            sets[int(n)][group] = 'original-'+i
    notes = {}
    for line in (OUT/'sku-notes.txt').read_text().splitlines():
        spec,kind,note=line.split(' ',2)
        for i in indices(spec):
            assert i not in notes
            notes[i]=kind,note
    assert len(notes)==len(candidates)==422
    rows=[]
    for i,(n,q,k,ids,titles) in enumerate(candidates,1):
        for oid in ids:
            seen[n,oid].append('sku-'+str(i))
        kind,note=notes[i]
        group=frozenset(ids) if kind!='no' else frozenset()
        if kind.startswith('-'):
            remove=set(map(int,kind[1:].split(',')))
            assert remove<=group
            group=group-remove
        if group:
            assert len(group)>=3
            for other in list(sets[n]):
                if group & other:
                    assert other<=group,(i,n,group,other)
                    del sets[n][other]
            sets[n][group]='sku-'+str(i)
        rows.append([i,n,q,k,json.dumps(ids),json.dumps(sorted(group)),note])
    write('sku-review.csv','case q_id query fragment candidates approved_subset reason',rows)
    for i,n,q,ids,*_ in read('proposal-review',OUT):
        for oid in json.loads(ids):
            seen[int(n),oid].append('neighbors-'+i)
    for i,n,q,numbers,ids,approved,reason in read('number-sets',OUT):
        group = frozenset(json.loads(ids))
        for oid in group:
            seen[int(n),oid].append('numbers-'+i)
        if approved == 'True':
            assert len(group) >= 3 and not any(group & prior for prior in sets[int(n)])
            sets[int(n)][group] = 'numbers-'+i
    return sets,seen


def report():
    expected,seen=gold()
    with gzip.open(OUT/'reviewed.csv.gz','rt',encoding='utf-8-sig') as f:
        labels={(int(r['q_id']),-int(r['signed_id'])):r for r in csv.DictReader(f,delimiter=';') if int(r['signed_id'])<0}
    metrics=Counter()
    offers=[]
    results=[]
    runs=[json.loads((RAW/'work'/f'{v}.json').read_text())[0] for v in ('base','new','enriched')]
    for (n,d),*trials in zip(snap(),*runs,strict=True):
        prices={o['id']:o['price'] for o in d['offers']}
        groups=[{frozenset(g):g[0] for g in trial[3] if len(g)>=3} for trial in trials]
        for tag,values in zip(('base','new','conditions'),groups):
            correct=set(expected[n]) & values.keys()
            extra=values.keys()-correct
            missed=expected[n].keys()-correct
            metrics[tag,'expected']+=len(expected[n])
            metrics[tag,'matched']+=len(correct)
            metrics[tag,'different']+=len(extra)
            for g in correct:
                assert prices[values[g]]==min(prices[i] for i in g)
            for g in sorted(values.keys()|expected[n].keys(),key=min):
                results.append([n,d['q'],tag,expected[n].get(g,''),json.dumps(sorted(g)),
                                values.get(g,''),min(prices[i] for i in g),
                                'exact' if g in correct else 'missing' if g in missed else 'different'])
        for o in d['offers']:
            i=o['id']
            row=labels[n,i]
            target=next((k for g,k in expected[n].items() if i in g),'')
            observed=next((json.dumps(sorted(g)) for g in groups[-1] if i in g),'')
            eligible=matches_query(d['q'],OfferInput(**o))
            offers.append([n,d['q'],i,o['shop'],o['title'],o['price'],row['decision'],row['best_by_meaning'],eligible,
                           ','.join(seen[n,i]),target,observed])
            metrics['offers','linked' if seen[n,i] else 'no_confirmed_triple']+=1
    assert len(offers)==18658
    write('membership.csv.gz','q_id query id shop title price decision best_by_meaning eligible_snapshot reviewed_sets approved_group grouped_with_conditions',offers)
    write('partitions.csv','q_id query version approved_group members actual_best lowest outcome',results)
    print(metrics)


if __name__=='__main__':
    report()
