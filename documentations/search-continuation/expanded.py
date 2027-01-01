"""Re-run historical extra searches. Never infer relevance from the returned rows."""
import ast
import gzip
import json
from pathlib import Path
from corpus import RAW, OUT, read, write
from grouping.search import title_matches

dest = Path(__file__).parent
plan={(s,q):kind for s,q,kind in read('expanded-plan',OUT)}
summary=[]
changes=[]
for path in sorted((RAW/'net/expanded').glob('*.json.gz')):
    data=json.load(gzip.open(path))
    s,q=data['shop'],data['q']
    kind=plan.pop((s,q))
    old=new=0
    for i,(t,y,c,e) in enumerate(data['checks'],1):
        extra=ast.literal_eval(e) if e else ()
        p=title_matches(q,t,category=c,extra=extra)
        old+=y
        new+=p
        if p!=y:
            changes.append([s,q,kind,i,t,c,e,y,p])
    summary.append([s,q,kind,len(data['checks']),old,new,len(data['rows']),data['error']])
assert not plan
write('final-expanded.csv','shop query origin checks before after saved error',summary,dest)
write('final-expanded-changes.csv','shop query origin id title category extra before after',changes,dest)
print(len(summary),len(changes),[sum(r[i] for r in summary) for i in range(3,7)])
