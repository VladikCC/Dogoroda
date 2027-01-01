import csv
from pathlib import Path
from grouping.search import title_matches
from corpus import read, write
dest=Path(__file__).parent
prev=dest.parent/'search-continuation'
old={int(i):a=='True' for f,l,i,y,a,k in read('blind-rows',prev) if l=='10'}
with (prev/'control.tsv').open() as f:
 rows=[]
 for j,r in enumerate(csv.DictReader(f,delimiter='\t'),1):
    y=r['expected']=='1'
    a=title_matches(r['query'],r['title'])
    if a!=y:print(j,r['query'],r['title'])
    rows.append([j,r['query'],r['title'],y,old[j],a])
print(len(rows),sum(r[3]==r[5] for r in rows))
write('previous.csv','id query title expected before after',rows,dest)
