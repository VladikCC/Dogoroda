"""Cross-reference blind decisions by original IDs and independently review unassigned rows."""
from collections import Counter
import json
import sys
from corpus import read, write, snap, OUT
from desk import expand, judgments, panels, indices, CODES, SHOW, BEST


def evidence():
    data = dict(snap())
    items = panels()
    labels = {(n,i):(code,note) for n,i,p,j,code,note in expand(items, judgments(items))}
    for k,(n,q,shop,title,_,refs) in enumerate(read('semantic/unclear'),1):
        ids = []
        ctx = []
        n = int(n)
        d = data[n]
        offers = {o['id']:o for o in d['offers']}
        for ref in refs.split(', '):
            kind,num = ref.split()
            i = int(num)
            if kind=='отбор':
                s,t,c,e,_ = d['checks'][i-1]
                extra = [c,e] if c or e else None
            else:
                o=offers[i]
                s,t,extra = o['shop'],o['title'],o['facts']
                i = -i
            assert (s,t)==(shop,title)
            ids.append(i)
            if extra and extra not in ctx:
                ctx.append(extra)
        yield k,n,q,shop,title,ids,ctx,[labels.get((n,i)) for i in ids]


def annotations():
    f=OUT/'dispute-notes.txt'
    notes={}
    if f.exists():
        for line in f.read_text().splitlines():
            if not line: continue
            spec,code,note=line.split(' ',2)
            for k in indices(spec):
                assert k not in notes and code in CODES and 1<=k<=596,k
                notes[k]=code,note
    return notes


if __name__=='__main__':
    notes=annotations()
    prev=None
    for k,n,q,s,t,ids,ctx,prior in evidence():
        if k in notes or all(r and r[0]!='?' for r in prior): continue
        if len(sys.argv)>1 and k not in indices(sys.argv[1]):continue
        if (q,s)!=prev:print('>',q,s)
        prev=q,s
        print(k,' '.join(t.split()),json.dumps(ctx,ensure_ascii=False) if ctx else '')
