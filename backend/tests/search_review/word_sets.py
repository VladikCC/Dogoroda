"""Alternative candidate retrieval. Never assign identities by word similarity."""
from collections import defaultdict
import csv
import gzip
import json
import re
from corpus import OUT, write, snap
from neighbors import signature

DESCRIPTORS = set('''фотоаппарат беззеркальный цифровой ноутбук системный блок процессор amd моноблок
    бытовой робот пылесос пылесосы напольный микроволновая печь свч телевизор смарт часы smart watch
    компьютер компьютерный комплект штук шт видеокарта графический видеоускоритель монитор игровой
    двухкамерный холодильник электрический шкаф духовой планшет планшетный смартфоны конструктор
    музыкальный инструмент наручные классические аналоговые электронные акустическая гитара усилитель мощности
    коляска прогулочная настольная игра детская детский детские игрушка фигурка сборная модель
    диван кровать угловой кресло прямой раскладной ламинат покрытие напольное линолеум
    жесткий диск накопитель внутренний оперативная память мышь беспроводная наушники гарнитура
    тонометр автоматический плечевой подушка книга настольный светильник потолочный бра люстра светодиодный'''.split())


def sets():
    with gzip.open(OUT/'membership.csv.gz','rt',encoding='utf-8-sig') as f:
        links = {(int(r['q_id']), int(r['id'])):set(r['reviewed_sets'].split(',')) - {''}
                 for r in csv.DictReader(f, delimiter=';')}
    for n,d in snap():
        by_terms = defaultdict(list)
        for o in d['offers']:
            words = set(signature(o['title']).split()) - DESCRIPTORS
            key = ''.join(sorted(words))
            if len(key) >= 3:
                by_terms[key].append(o)
        for key,rows in by_terms.items():
            if len(rows)<3 or set.intersection(*(links[n,o['id']] for o in rows)):
                continue
            yield n, d['q'], key, rows


if __name__ == '__main__':
    data = list(sets())
    for i,(n,q,k,rows) in enumerate(data,1):
        print(i,n,len(rows),'|'.join(dict.fromkeys(r['title'] for r in rows)))
    notes = [
        'Только у GTX указана единица продажи. Остальные четыре уже сверены в исходном наборе 17.',
        'Не у всех указан угол. У всех стартовая цена и несколько вариантов.',
        'Софт с возможностью раскладывания указана только в части карточек, несколько исполнений.',
        'Айва с несколькими вариантами. Одинаковый серый цвет не подтверждает одинаковую обивку.',
        'Доменика прямая и угловая.',
        'Не подтверждены спальное место и ткань Кейт, стартовые цены.',
        'Прямая и угловая Тисса разной формы.',
        'Мятный цвет Тисса не идентифицирует материал и спальное место.',
        'Видо предлагается в нескольких вариантах по цене от.',
        'Карат Люкс, не везде указана форма. Карточка с вариантами.',
        'Рио без модели, размера, обивки и данных о механизме во всех предложениях.',
        'Одинаковый корпус Canon EOS R7 без объектива. Подтверждено после прогона по трём страницам camera-body.csv.',
    ]
    assert len(notes) == len(data)
    write('word-sets.csv','case q_id query members approved_all reason',
          ([i,n,q,json.dumps([r['id'] for r in rows]),i==12,notes[i-1]]
           for i,(n,q,k,rows) in enumerate(data,1)))
