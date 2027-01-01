from pathlib import Path
import csv
dest=Path(__file__).parent
rows=[]
for row in (dest/'products.txt').read_text().splitlines():
    kind,brand,model,other,part=row.split('|')
    title=f'{kind} {brand} {model}'
    for i,query in enumerate([title, f'{brand} {model}', f'{kind} {model}', f'{model} {brand}', f'{model} {kind}']):
        negative=[f'{kind} {brand} {other}', f'{part} для {brand} {model}',
                  f'Ремонт {title}', f'{brand} {other} {kind}', f'{kind} {brand} {other} в комплекте'][i]
        rows.extend([(query,title,1),(query,negative,0)])
assert len(rows)==len(set(rows))==500
with open(dest/'control.tsv','w') as f:
    w=csv.writer(f,delimiter='\t')
    w.writerow(['query','title','expected'])
    w.writerows(rows)
