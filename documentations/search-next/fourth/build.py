from pathlib import Path
import csv
dest=Path(__file__).parent
rows=[]
for row in (dest/'units.txt').read_text().splitlines():
    kind,brand,n,m,unit=row.split()
    title=f'{kind} {brand} {n} {unit}'
    other=f'{kind} {brand} {m} {unit}'
    for query in [title, f'{brand} {n}{unit}', f'{kind} {n} {unit}', f'{n}{unit} {brand}', f'{n} {unit} {kind} {brand}']:
        rows.extend([(query,title,1),(query,other,0)])
assert len(rows)==len(set(rows))==500
with open(dest/'control.tsv','w') as f:
    w=csv.writer(f,delimiter='\t')
    w.writerow(['query','title','expected'])
    w.writerows(rows)
