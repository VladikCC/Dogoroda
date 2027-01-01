"""Write a separate review of the frozen search snapshot, without network or database."""
import csv
import gzip
import json
from collections import Counter, defaultdict
from contextlib import ExitStack

from grouping.best_offer import featured_groups
from grouping.models import OfferInput
from grouping.search import title_matches
from replay_search import DEFAULT
from semantic_reference import buckets, fingerprint, relevance


def evaluate():
    folder = DEFAULT.parent / 'semantic'
    folder.mkdir(exist_ok=True)
    stats = Counter()
    with ExitStack() as stack:
        def table(name, header):
            stream = stack.enter_context((folder / name).open('w', encoding='utf-8-sig', newline=''))
            writer = csv.writer(stream, delimiter=';')
            writer.writerow(header.split(';'))
            return writer.writerow

        pending = defaultdict(list)
        unclear = table('unclear.csv', '№;Запрос;Магазин;Название;Причина;Этап и номера строк внутри запроса')
        recovered = table('recovered.csv', '№;Запрос;Номер;Магазин;Название;Совпадение по описанию с ID группы;Строк с тем же описанием')
        summary = table('queries.csv', '№;Запрос;Проверки;Возвращено фильтром;Исключено фильтром;Неясно;Расхождения;Предложения снимка;Группы до;Группы после')
        detail = table('decisions.csv', '№;Запрос;Этап;Номер;Магазин;Название;Оценка;Обоснование;Прежде;Теперь;Проверить;Группа до;Группа после')
        groups = table('groups.csv', '№;Запрос;ID до;ID после;Одинаковое описание и факты;Состав полный;Минимальная цена;Пример')
        candidates = table('candidates.csv', '№;Запрос;ID;Название;Группа')
        stream = stack.enter_context(gzip.open(DEFAULT, 'rt', encoding='utf8'))
        for n, line in enumerate(stream, 1):
            d = json.loads(line)
            q, rows = d['q'], d['offers']
            previous = d['groups']
            data = [OfferInput(**x) for x in rows]
            results = featured_groups(q, data)
            assert results == featured_groups(q, data[::-1]), q
            actual = [[g.best_offer_id, *g.other_offer_ids] for g in results if g.other_offer_ids]
            old = {i: g[0] for g in previous for i in g}
            new = {i: g[0] for g in actual for i in g}
            assert len(new) == sum(map(len, actual))
            by_id = {x['id']: x for x in rows}
            classes = buckets(rows)
            index = {}
            for a in classes:
                ids = {x['id'] for x in a}
                for i in ids:
                    index[i] = ids
            group_text = {fingerprint({'title': by_id[g[0]]['title']}): g[0] for g in actual}
            returned = []
            for a in classes:
                if len(a) >= 3:
                    ids = [x['id'] for x in a]
                    candidates([n, q, ids, a[0]['title'], new.get(ids[0], '')])
                    stats['candidate sets'] += 1
            for g in previous + [g for g in actual if g not in previous]:
                eq = index[g[0]]
                groups([n, q, g if g in previous else '', g if g in actual else '',
                        int(set(g) <= eq), int(set(g) == eq),
                        min(by_id[i]['price'] for i in g), by_id[g[0]]['title']])
                if g in actual:
                    assert len(g) >= 3
                    assert by_id[g[0]]['price'] == min(by_id[i]['price'] for i in g)
                    if set(g) != eq:
                        stats['review groups'] += 1
            stats.update(queries=1, groups=len(actual), grouped=len(new), offers=len(rows),
                         changed_groups=int(previous != actual), checks=len(d['checks']))
            count = Counter()
            def record(stage, i, shop, title, cat, before, now):
                label, why = relevance(q, title, cat)
                status = 'неясно' if label == '?' else 'расхождение' if (label == '+') != now else ''
                count[status] += 1
                stats[stage + ' ' + label] += 1
                if label == '?':
                    pending[(n, q, shop, title, why)].append(f'{stage} {i}')
                if status:
                    stats[stage + ' ' + status] += 1
                if stage == 'отбор':
                    if now and not before:
                        returned.append((i, shop, title, fingerprint({'title': title})))
                    if now != before:
                        count['added' if now else 'removed'] += 1
                        stats['added' if now else 'removed'] += 1
                    stats['прежде ' + str(before)] += 1
                elif not now:
                    stats['offer retest negative'] += 1
                detail([n, q, stage, i, shop, title, label, why, int(before), int(now), status,
                        old.get(i, '') if stage == 'карточка' else '', new.get(i, '') if stage == 'карточка' else ''])

            for i, (shop, title, cat, extra, before) in enumerate(d['checks'], 1):
                record('отбор', i, shop, title, cat, before, title_matches(q, title, category=cat, extra=extra))
            frequency = Counter(k for _, _, _, k in returned)
            for i, shop, title, k in returned:
                recovered([n, q, i, shop, title, group_text.get(k, ''), frequency[k]])
                stats['potential members'] += int(k in group_text)
            for x in rows:
                cat = (x['facts'] or {}).get('category', '')
                record('карточка', x['id'], x['shop'], x['title'], cat, True,
                       title_matches(q, x['title'], category=cat))
            summary([n, q, len(d['checks']), count['added'], count['removed'], count['неясно'],
                     count['расхождение'], len(rows), len(previous), len(actual)])
        for key, references in pending.items():
            unclear([*key, ', '.join(references)])
        control = stack.enter_context((DEFAULT.parent / 'control.csv').open(encoding='utf-8-sig'))
        for row in list(csv.reader(control, delimiter=';'))[1:]:
            shop, q, code, title, expected, before, returned = row
            now = title_matches(q, title)
            stats['control'] += 1
            stats['control differences'] += int(now != bool(int(expected)))
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    evaluate()
