"""Audit linkage only. None of the judgments below enter production code."""
from pathlib import Path
import csv,gzip,json
from corpus import OUT, read, write
dest=Path(__file__).parent
old=dest.parent/'search-continuation'
causes={
    'Кириллическое название иностранной марки или серии': [9,39,139,147,167,219,237,289,327,419,449,487],
    'Назначение машинки ошибочно принято за совместимость': [43,45,49],
    'Неявное фокусное расстояние объектива в мм': [59],
    'Самостоятельный буквенно-цифровой суффикс индекса с дефисом': [97],
    'Литры рюкзака нормализованы в миллилитры, в запросе единицы опущены': [113,119],
    'Коврик для вида спорта принят за принадлежность к устройству': [223,225,227],
    'Количество штук в упаковке указано без единицы': [301,305,309],
    'Краткое название категории настольных игр': [337],
    'Не учтены формы множественного числа или полная запись меры': [339,457,467],
    'Неявная ширина корешка папки': [361],
    'Кириллическое А в формате бумаги, для 375 также плотность на м²': [367,373,375],
}
why={i:k for k,ids in causes.items() for i in ids}
before={int(r[0]):r for r in read('previous',dest)}
assert set(why)=={i for i,r in before.items() if r[3]!=r[4]}
assert all(r[3]==r[5] for r in before.values())
write('misses.csv','id query positive expected before actual reason negative negative_actual',
      [before[i]+[why[i],before[i+1][2],before[i+1][5]] for i in sorted(why)],dest)
labels={tuple(r[:2]):r for r in read('final-decisions',dest)}
with gzip.open(OUT/'reviewed.csv.gz','rt',encoding='utf-8-sig') as f:
    review={(r['q_id'],r['signed_id']):r for r in csv.DictReader(f,delimiter=';')}
cases=[]
for r in read('added',old):
    key=tuple(r[:2])
    source=review[key]
    assert labels[key][-1]=='FN' and labels[key][4]==r[4]
    # The old policy treated another model as a secondary result.
    reason=('Добавленный префикс LX меняет серию DR' if 'Wortex' in r[2] else
            'Запрошена базовая конфигурация. В названии другая редакция '+next(
                s for s in ('Pro Max','Plus','Pro') if s in r[4]))
    cases.append([*r[:5],source['class'],source['reason'],r[7],False,labels[key][-2],reason])
assert len(cases)==28
write('editions.csv','q_id signed_id query shop title old_class old_reason old_show strict_show actual reason',cases,dest)
details={
96:'PA-300 C в разделе блоков питания, роль не подтверждена как инструмент. Лидер электрогитара.',
99:'В разделе планшетов. Диагональ и цвет не устанавливают ревизию сенсора. Показывать без выделения.',
100:'Мышь только под заказ. Сравнивать доступные товары с обычной ценой.',
108:'BP-41 и AML72-01 имеют роль аксессуара в карточках. Лидер объектив.',
173:'WA371 в каталоге принадлежностей микрофонов. Лидер SV100-A.',
199:'PSD-230 EU в аксессуарах, пианино в составе расширенных комплектов. Нет надёжного лидера.',
223:'У Conquest несколько референсов с одной ценой. В текущей выдаче извлечены разные артикулы.',
400:'Усечённый запрос без вида устройства и артикула сенсора. Не выделять.'
}
snapshot={int(r[0]):r for r in read('final-leaders',dest)}
initial={int(r[0]):r for r in read('final-leaders',old) if r[4]=='False'}
assert initial.keys()==details.keys()
actual={int(r[0]):r for r in read('actual',dest) if r[0]!='0'}
verified=[]
for n,reason in details.items():
    live=actual[n]
    assert initial[n][1]==live[2]
    verified.append([n,live[2],live[1],initial[n][5],snapshot[n][5],live[-1],live[-2],live[4],reason])
write('leaders.csv','q_id query shop initial historical_after live_after price partial reason',verified,dest)
old_changes=list(read('final-expanded-changes',old))
now=list(read('expanded-changes',dest))
assert all(r in now for r in old_changes)
delta=[r for r in now if r not in old_changes]
assert len([r for r in delta if r[0] in ('dns','newton')])==37
assert {r[1] for r in delta if r[0]=='santime'}=={'L4008','L4229-B','L4502-B'}
assert len(delta)==40
reasons={'newton':'Плита Гефест серии 6100', 'dns':'Ноутбук Asus семейства Vivobook',
         'santime':'Точный артикул смесителя после назначения, подтверждён запросом магазина'}
write('expanded-delta.csv','shop query origin id title category extra before after rationale',
      [r+[reasons[r[0]]] for r in delta],dest)
