"""Re-use pair audit and search for exact spelling variants without production profile keys."""
import json
import re
from collections import Counter, defaultdict
from itertools import combinations
from replay import table, dest
from corpus import snap, write

status={(int(r['q_id']),int(r['id'])):r for r in table('offer-status.csv.gz')}
neighbors={(int(r['q_id']),int(r['id'])):[int(i) for i in r['closest_ids'].split(',') if i]
           for r in table('neighbors.csv.gz')}
assert neighbors.keys()==status.keys()

def fingerprint(t):
    t=t.lower().replace('ё','е')
    return ''.join(sorted(re.findall(r'[а-яa-z0-9]+',t)))

candidates=[]
counts=Counter()
for n,d in snap():
    entries={o['id']:o for o in d['offers']}
    strict=defaultdict(set)
    refs=defaultdict(set)
    sets=set()
    for i,o in entries.items():
        row=status[n,i]
        counts[row['identity_status']]+=1
        strict[fingerprint(o['title'])].add(i)
        for ref in re.findall(r'(?<!\w)(?=[a-z0-9.-]*\d)(?=[a-z0-9.-]*[a-z])[a-z0-9-]{7,}(?!\w)',o['title'].casefold()):
            refs[ref].add(i)
        for j,k in combinations(neighbors[n,i],2):
            if k in neighbors[n,j] and i in neighbors[n,k] and all(
                    fingerprint(entries[x]['title'])==fingerprint(o['title']) for x in (j,k)):
                counts['closed_neighbor_triples_directed']+=1
    for reason,buckets in [('spelling',strict),('reference',refs)]:
        for key,bucket in buckets.items():
            if len(bucket)<3 or tuple(sorted(bucket)) in sets:
                continue
            sets.add(tuple(sorted(bucket)))
            if all(set(json.loads(status[n,i]['actual_group']))>=bucket for i in bucket):
                continue
            candidates.append([n,d['q'],reason,key,sorted(bucket),
                ','.join(sorted({status[n,i]['identity_status'] for i in bucket})),
                json.dumps([entries[i]['title'] for i in sorted(bucket)],ensure_ascii=False)])
write('potential.csv','q_id query basis key ids status titles',candidates,dest)
print(counts,len(candidates))
