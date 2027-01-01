"""Look beyond shared contiguous SKU tokens for a further cross-shop review."""
import csv
import gzip
import json
import re
import sys
from collections import defaultdict
from corpus import OUT, snap, write


def batches():
    with gzip.open(OUT/'membership.csv.gz','rt',encoding='utf-8-sig') as f:
        visited = {(int(r['q_id']),int(r['id'])) for r in csv.DictReader(f,delimiter=';')
                   if r['reviewed_sets'].startswith(('original-', 'sku-', 'neighbors-'))}
    for n,d in snap():
        by_code = defaultdict(list)
        for r in d['offers']:
            digits = tuple(int(x) for x in re.findall(r'\d+',r['title']))
            if digits:
                by_code[tuple(sorted(digits))].append(r)
        for key,rs in by_code.items():
            if len(rs)<3 or all((n,r['id']) in visited for r in rs):
                continue
            if len(set(r['shop'] for r in rs))>1 and sum(len(str(x)) for x in key)>=4:
                yield n,d['q'],key,rs


if __name__ == '__main__':
    data = list(batches())
    if len(sys.argv)>1:
        for i,(n,q,k,rows) in enumerate(data,1):
            if int(sys.argv[1])<=i<=int(sys.argv[2]):
                print(i,n,len(rows),'|'.join(dict.fromkeys(r['title'] for r in rows)))
    else:
        from desk import indices
        notes = {}
        for line in (OUT/'number-notes.txt').read_text().splitlines():
            spec, text = line.split(' ',1)
            for i in indices(spec):
                assert i not in notes
                notes[i] = text
        assert set(notes)==set(range(1, len(data)+1))
        write('number-sets.csv','case q_id query numbers ids merge_all reason',
              ([i,n,q,json.dumps(k),json.dumps([r['id'] for r in rows]),i == 107,notes[i]]
               for i,(n,q,k,rows) in enumerate(data,1)))
