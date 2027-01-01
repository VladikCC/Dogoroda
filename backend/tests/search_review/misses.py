"""Preserve original targets. Counterfactual context is evaluated separately."""
from collections import Counter
import json
from corpus import RAW, write
from grouping.search import title_matches

CONTEXT={
    'фен dyson':('Фены',()),
    'часы casio':('Часы',()),
    'холодильник атлант':('Холодильники',()),
    'манжета для тонометра':('Комплектующие для тонометра',()),
    'bosch hbg536eb4':('',('bosch',)),
}


def report():
    before,after=[json.loads((RAW/'work'/f'{tag}.json').read_text())[1] for tag in ('base','new')]
    rows=[]
    for a,b in zip(before,after,strict=True):
        assert a[:-1]==b[:-1]
        kind,query,spelling,title,yes,shop,passed=a
        if not yes or passed: continue
        category,extra=CONTEXT.get(query,('',()))
        if category or extra:
            reason='В заголовке нет категории' if category else 'В заголовке нет бренда'
        elif query=='чехол iphone 16':
            reason='Эталон ожидает совместимость, но указан другой корпус Plus или Pro Max'
        elif query=='пушкин':
            reason='Опечатка в сочетании с родительным падежом фамилии'
        elif query in ('телевизор 55','монитор 27'):
            reason='Опечатка в типе устройства, диагональ обозначена в индексе или явно'
        elif query=='canon':
            reason='Пропуск буквы короткого бренда'
        else:
            assert query in ('кукла барби','краска белая')
            reason='Опечатка в слове с другим написанием после нормализации'
        trial=title_matches(spelling,title,category=category,extra=extra) if category or extra else ''
        rows.append([kind,query,spelling,shop,title,yes,passed,b[-1],reason,category,','.join(extra),trial])
    print(Counter((r[0],r[7],r[-1]) for r in rows))
    assert Counter(r[0] for r in rows)=={'original':11,'typo':69}
    write('misses.csv','kind query spelling shop title expected before after reason assumed_category assumed_brand with_assumed_context',rows)


if __name__=='__main__':
    report()
