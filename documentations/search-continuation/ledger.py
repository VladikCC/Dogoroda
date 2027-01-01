"""Join manually reviewed cases by stable record number. Do not edit the historical labels."""
from collections import Counter
import gzip
import json
from pathlib import Path
from corpus import OUT, RAW, read, write, snap, unquote
from grouping.search import title_matches

dest=Path(__file__).parent
causes={}
for line in (dest/'causes.txt').read_text().splitlines():
    spans,kind,reason=line.split(' ',2)
    for span in spans.split(','):
        a,_,b=span.partition('-')
        for index in range(int(a),int(b or a)+1):
            assert index not in causes,index
            causes[index]=(kind,reason)
assert set(causes)==set(range(1,570)),set(range(1,570))-causes.keys()
sources={
    232:'https://hobbyworld.ru/manchkin-memi',
    239:'https://funmill.ru/games/munchkin-vkusnyashki/',
    242:'https://hobbygames.ru/manchkin-chudo-monstri/rules',
    126:'https://mersi.by/catalog/malogabaritnye-divany/bobrujskaya-fabrika-elisej-mg000054',
    433:'https://santehall.by/catalog/keramika-installyatsii/installyatsii/23851/',
    520:'https://deal.by/p152570336-zamena-displeya-apple.html',
    521:'https://deal.by/p42722177-zamena-ekrana-iphone.html',
}
for i,j in [(347,232),(348,239),(350,242)]:
    sources[i]=sources[j]

live={}
runs=[]
for tag in ['before','changed','fresh','platform','retry','books','more','followup','radio']:
    with gzip.open(dest/(tag+'.jsonl.gz')) as f:
        for i,r in enumerate(map(json.loads,f),1):
            key=r['shop'],r['query'].strip().casefold()
            rows=r.get('items',[])
            win=min(((price,t) for t,price,k,m in rows if m),default=(None,None))
            runs.append([tag,i,*key,r.get('status'),r.get('error'),bool(r.get('failed')),bool(r.get('limited')),
                         bool(r.get('pages')),r.get('seconds'),len(rows),*win])
            live[key]=tag,rows
write('live-index.csv','file line shop query status error partial limited next seconds cards eligible_price eligible_title',runs,dest)

def evidence(shop,q,t):
    tag,items=live.get((shop,q.strip().casefold()),('',[]))
    for title,price,kind,eligible in items:
        if title==t or title.startswith(t+' — '):
            return tag,title,price,kind,eligible
    return tag,None,None,None,None

decisions={(int(n),int(i)):r for n,i,*r in read('final-decisions',dest)}
ledger=[]
for index,row in enumerate(read('remaining',OUT),1):
    result,n,q,i,shop,t,context,panel,pos,label,why,y,old,prior=row
    key=int(n),int(unquote(i))
    kind,reason=causes[index]
    if key[1]>0:
        item=decisions.pop(key)
        assert item[:3]==[q,shop,t] and item[-4:-2]==[y,prior],(key,item,row)
        actual,score=item[-2:]
    else:
        assert result=='unknown'
        actual,score=None,'offer_only'
    ledger.append([index,*row,kind,reason,'True' if kind=='7' else y,sources.get(index,''),actual,score,*evidence(shop,q,t)])
assert len(ledger)==569
write('cases.csv','index result q_id query signed_id shop title context panel row decision reason expected legacy before category interpretation revised_expected source actual score live_file live_title price kind eligible',ledger,dest)
added=[]
for (n,i),(q,s,t,c,e,y,p,a,k) in decisions.items():
    assert k=='FN'
    added.append([n,i,q,s,t,c,e,y,p,a,k,'Другая модификация телефона' if 'iPhone' in q else 'Иной префикс серии инструмента'])
write('added.csv','q_id signed_id query shop title category extra expected prior actual result reason',added,dest)
print(Counter(r[20] for r in ledger),len(added),'live title',sum(bool(r[22]) for r in ledger))

expected={}
for line in (dest/'leaders.txt').read_text().splitlines():
    ids,target,why=line.split(' ',2)
    for n in ids.split(','):
        expected[int(n)]=(int(target) if target!='none' else None,why)
before={int(r[0]):r for r in read('before-leaders',dest) if r[4]=='False'}
after={int(r[0]):r for r in read('final-leaders',dest)}
assert set(expected)==set(before) and len(expected)==35
leaders=[]
for n,d in snap():
    if n not in expected: continue
    target,reason=expected[n]
    ref=d['offers'][target-1] if target else {}
    row=after[n]
    leaders.append([n,d['q'],before[n][2],before[n][5],target,ref.get('title'),ref.get('price'),reason,
                    row[2],row[5],row[3],str(target or '')==row[2],row[4],row[6]])
write('leaders.csv','q_id query before_id before_title candidate_id candidate_title candidate_price review after_id after_title after_price aligned old_eligibility shop',leaders,dest)
print('leaders',len(leaders),sum(r[11] for r in leaders))
misses=[]
for k,q,s,t,y,shop,_ in json.loads((RAW/'work/new.json').read_text())[1]:
    if y and not title_matches(s,t):
        reason={'bosch hbg536eb4':'Производитель отсутствует в тексте. В Shop.by есть полные имена',
            'манжета для тонометра':'Прибор из категории, модель AD2240 найдена на Tonometr',
            'холодильник атлант':'Категория 1k. ХМ 4008-022 найден',
            'чехол iphone 16':'Другая модификация, старая положительная метка спорна',
            'фен dyson':'Категория 1k, вариант Straight+Wavy отдельно от Curly+Coily',
            'часы casio':'Категория часов. На 1k проверен G-Shock без цен, наличие Edifice не подтверждено'}[q.lower()]
        misses.append([k,q,s,shop,t,y,False,reason])
write('examples.csv','set query variant shop title expected actual observation',misses,dest)

# Record-level review of differences against the additional captured decisions.
judgments=[
    (1,False,'Аналог наушников'),
    (4,False,'Гарнитура и контроллеры вместо консоли'),
    (5,True,'Совпадают оба габарита матраса'),
    (7,False,'Предложение аренды гитары'),
    (8,False,'Персонаж лишь пример в учебнике'),
    (9,True,'Автор и произведение подтверждены, перестановка букв'),
    (10,None,'Неясно, запрошена ли услуга или деталь'),
    (11,True,'Артикул совместимого картриджа без требования оригинальности'),
    (12,False,'Контроллер вместо VR-комплекта'),
    (13,None,'Повтор общего слова не идентифицирует дополнение'),
    (19,False,'Pro Max не равен Pro'),
    (21,False,'По индексу планшета предложен сенсор'),
    (24,False,'Копия дисплея без запроса копии'),
    (29,False,'Предложена деталь устройства'),
    (34,True,'Модель и серия ручки, указанный диаметр совпадает'),
    (35,True,'Транслитерация марки электроинструмента'),
    (37,True,'Межблочный аудиокабель запрошенной марки'),
    (38,True,'Перестановка в названии уплотнителя'),
    (42,True,'Артикул фурнитуры'),
    (43,False,'Добавлен индекс -1'),
    (44,True,'Конструктор в составе игрушки, вторичный результат')
]
review=[]
for j,row in enumerate(read('final-expanded-changes',dest),1):
    _,y,why=next(a for a in judgments if j<=a[0])
    review.append([j,*row,y,why])
assert len(review)==44
write('expanded-review.csv','row shop query origin id title category extra before actual expected rationale',review,dest)
