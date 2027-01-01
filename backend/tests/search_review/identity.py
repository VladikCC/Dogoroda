"""Read candidate sets without prior verdicts or relevance scores."""
from collections import Counter, defaultdict
from corpus import RAW, OUT, read, snap, write
import json
import sys


def cases():
    snapshots = {n:{r['id']:r for r in d['offers']} for n,d in snap()}
    result = {}
    for i,(n,q,ids,*_) in enumerate(read('semantic/candidates'),1):
        members = [snapshots[int(n)][j] for j in json.loads(ids)]
        result[i] = int(n),q,members
    assert len(result)==350
    return result


def signatures(members):
    return Counter((r['title'],json.dumps(r['facts'] or {},sort_keys=True,ensure_ascii=False,separators=(',',':')))
                   for r in members)


def view(start,end):
    seen = {}
    for i,(n,q,members) in cases().items():
        if not start<=i<=end:
            continue
        signature = signatures(members)
        key = tuple(sorted(signature))
        if key in seen:
            print(i,'=',seen[key],len(members))
            continue
        seen[key] = i
        print(i,' | '.join(str(v)+'×'+t+(' '+f if f!='{}' else '') for (t,f),v in signature.items()))


if __name__ == '__main__':
    view(*map(int,sys.argv[1:]))


def report():
    from desk import indices
    labels = {}
    for line in (OUT/'identity.txt').read_text().splitlines():
        keys,label,note = line.split(' ',2)
        for i in indices(keys):
            assert i not in labels
            labels[i] = label=='yes',note
    assert set(labels)==set(range(1,351)),set(range(1,351))-set(labels)
    rows = []
    baseline = {int(n):[set(g) for g in json.loads(before) if len(g)>=3]
                for n,q,_,_,_,_,before,after in read('replay',OUT)}
    current = {int(n):[set(g) for g in json.loads(after) if len(g)>=3]
               for n,q,_,_,_,_,before,after in read('replay',OUT)}
    for i,(n,q,members) in cases().items():
        ids = {x['id'] for x in members}
        label,note = labels[i]
        rows.append([i,n,q,members[0]['title'],json.dumps(sorted(ids)),min(r['price'] for r in members),
                     label,ids in baseline[n],ids in current[n],note])
    print(Counter(tuple(r[6:9]) for r in rows))
    print('outside sets',sum(map(len,baseline.values()))-sum(r[7] for r in rows))
    write('identity.csv','set q_id query example ids min_price expected before after reason',rows)
