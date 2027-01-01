"""Blind final evaluation, run only after code freeze. No training on this output."""
import csv
from collections import Counter
import hashlib
from pathlib import Path
from corpus import write
from grouping.search import title_matches

dest=Path(__file__).parent
sample=dest/'control.tsv'
assert hashlib.sha256(sample.read_bytes()).hexdigest()=='b4d3e477e978e919d5be78d4a283cf5b9f7ef9bd2893c45afd5168e256367c56'
with sample.open(newline='') as f:
    rows=list(csv.DictReader(f,delimiter='\t'))
assert len(rows)==len({(r['query'],r['title']) for r in rows})==500
assert Counter(r['expected'] for r in rows)=={'1':250,'0':250}
summary=[]
report=[]
for fuzzy,limit in [(False,0)]+[(True,n) for n in (0,1,5,10,15,25,50,99,100)]:
    counts=Counter()
    for i,r in enumerate(rows,1):
        expected=r['expected']=='1'
        actual=title_matches(r['query'],r['title'],fuzzy,limit)
        key=('T' if expected==actual else 'F')+('P' if actual else 'N')
        counts[key]+=1
        report.append([fuzzy,limit,i,expected,actual,key])
    tp,tn,fp,fn=[counts[k] for k in ('TP','TN','FP','FN')]
    summary.append([fuzzy,limit,tp,tn,fp,fn,round(tp/(tp+fp),5),round(tp/(tp+fn),5)])
    print(summary[-1])
write('blind.csv','fuzzy inaccuracy TP TN FP FN precision recall',summary,dest)
write('blind-rows.csv','fuzzy inaccuracy record expected actual result',report,dest)
