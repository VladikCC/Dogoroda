"""Report separately after excluding any product title used by either former control."""
from collections import Counter
import csv
from pathlib import Path
from corpus import read,write
dest=Path(__file__).parent
def sample(folder):
    with open(folder/'control.tsv') as f:
        return list(csv.DictReader(f,delimiter='\t'))
prior=sample(dest.parent)+sample(dest.parent.parent/'search-continuation')
old={x['title'].casefold() for x in prior}
rows=sample(dest)
keys={i for i,x in enumerate(rows,1) if x['title'].casefold() not in old}
counts=Counter(k for f,l,i,y,a,k in read('blind-rows',dest) if l=='10' and int(i) in keys)
assert sum(counts.values())==len(keys)
print(len(keys),counts)
write('disjoint.csv','total TP TN FP FN excluded_ids',
      [[len(keys),*[counts[k] for k in ('TP','TN','FP','FN')],sorted(set(range(1,501))-keys)]],dest)
