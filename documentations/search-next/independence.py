"""Exclude any product title already present in an earlier 500-pair control."""
from collections import Counter
import csv
from pathlib import Path
from corpus import read,write
dest=Path(__file__).parent
seen=set()
products=set()
out=[]
for d in [dest.parent/'search-continuation',dest,dest/'second',dest/'third',dest/'fourth']:
    rows=list(csv.DictReader(open(d/'control.tsv'),delimiter='\t'))
    pairs=[(x['query'].casefold(),x['title'].casefold()) for x in rows]
    test={i for i,(q,t) in enumerate(pairs,1) if t not in products}
    counts=Counter(k for f,l,i,y,a,k in read('blind-rows',d) if l=='10' and int(i) in test)
    assert sum(counts.values())==len(test)
    out.append([d.name,len(set(pairs)&seen),len(test),*[counts[k] for k in ('TP','TN','FP','FN')]])
    products.update(t for q,t in pairs)
    seen.update(pairs)
print(out)
write('independent.csv','control repeat_pairs unseen_titles_rows TP TN FP FN',out,dest)
