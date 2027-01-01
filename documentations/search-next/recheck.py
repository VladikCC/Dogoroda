"""Re-evaluate the opened control. Retain the original label, including row 403."""
import csv
from pathlib import Path
from corpus import read,write
from grouping.search import title_matches
dest=Path(__file__).parent
before={int(i):a=='True' for f,l,i,y,a,k in read('blind-rows',dest) if l=='10'}
reasons={
 'Транскрипция иностранного имени при совпадении категории':[17,55,99,177,185,229,347],
 'Часть тела после «для» и падеж':[23,27],
 'Пересказ книги вместо издания':[62,64,66,68,70],
 'Редакция инструмента отличается от базовой':[72,74,76,78,80],
 'Синоним категории':[103,253],
 'Знак ударения':[129],
 'Женская одежда':[167],
 'Составной код товара':[175,487],
 'Профиль шины распознан как память':[197],
 'Вязкость масла с дефисом':[241,247],
 'Диапазон фокусных расстояний без единицы':[273],
 'Количество предметов в наборе':[333,339],
 'Спорно. OnePlus 12 — самостоятельная модель. У Nord 4 число 12 означает ОЗУ. Сохраняем отказ и исходную метку.':[403],
 'Назначение бумаги и формат':[445],
 'Мебель под товар вместо самого товара':[492,494,498,500],
}
why={i:k for k,v in reasons.items() for i in v}
rows=[]
for i,x in enumerate(csv.DictReader(open(dest/'control.tsv'),delimiter='\t'),1):
    y=x['expected']=='1'
    actual=title_matches(x['query'],x['title'])
    if y!=before[i]:
        rows.append([i,x['query'],x['title'],y,before[i],actual,why[i]])
    else:
        assert actual==y,(i,x)
assert len(rows)==37
write('rechecked.csv','id query title original before after reason',rows,dest)
print(len(rows),sum(r[3]==r[5] for r in rows))
