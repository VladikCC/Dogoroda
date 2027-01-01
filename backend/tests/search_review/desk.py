"""Blind reading desk. Presents all titles. Expands explicit reviewer ranges, never infers a label."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
import sys
import os

from corpus import ALIASES, snap, OUT, RAW, write

# Uppercase means shown and eligible on meaning only (price/condition checked separately).
# Lowercase positive entries are relevant but should not be highlighted.
CODES = {
    'Y': 'полное совпадение', 'D': 'подвид запрошенного товара', 'B': 'товар запрошенного бренда',
    'F': 'назначение или свойство подтверждено', 'E': 'эквивалентное написание или единицы',
    'A': 'запрошенная принадлежность', 'L': 'запрошенный расходник или деталь',
    'H': 'явно запрошенный набор', 'V': 'запрошенная услуга',
    'p': 'подходит к семейству, другая редакция', 'k': 'в комплекте с запрошенным товаром',
    't': 'связанный подвид широкого запроса', 'u': 'подходит, состояние или цена несопоставимы',
    'b': 'фирменная принадлежность по запросу бренда', 'l': 'фирменная деталь по запросу бренда',
    'j': 'подходит, но неполная или неоднозначная конфигурация',
    'n': 'иной предмет или тематика', 'm': 'другая модель, серия или артикул',
    'f': 'несовместимая характеристика', 'w': 'нет запрошенного признака', 'g': 'иной бренд',
    'a': 'отдельная принадлежность или совместимость', 'z': 'запчасть',
    'r': 'расходник', 's': 'услуга', 'c': 'копия или макет', 'o': 'аналог или сравнение',
    'x': 'комплект другого назначения', 'i': 'несовместимая версия принадлежности',
    'h': 'упоминание или омоним', 'e': 'другой тип товара той же тематики',
    'd': 'обратное направление совместимости', 'q': 'отдельное дополнение или другая редакция',
    '?': 'недостаточно данных',
}
SHOW = set('YDBFEALHVpktublj')
BEST = set('YDBFEALHV')
LOG = OUT / 'judgments.txt'


def build():
    qq = {}
    cross = defaultdict(lambda: defaultdict(list))
    for n, d in snap():
        qq[n] = d['q']
        for i, (shop, title, cat, extra, _) in enumerate(d['checks'], 1):
            evidence = {'category': cat} if cat else {}
            if extra:
                evidence['extra'] = extra
            cross[shop, title, meta(evidence)][n].append(i)
        for o in d['offers']:
            s = ALIASES.get(o['shop'], o['shop'])
            facts = {k: v for k, v in (o['facts'] or {}).items() if k != 'price_kind'}
            cross[s, o['title'], meta(facts)][n].append(-o['id'])
    runs = defaultdict(list)
    for (s, title, info), entries in cross.items():
        runs[s, tuple(entries)].append((title, info, list(entries.values())))
    panels = []
    for (s, ids), values in sorted(runs.items(), key=lambda x: (-len(x[1]), x[0])):
        values.sort(key=lambda t: (t[0].casefold(), t[0], t[1]))
        for offset in range(0, len(values), 120):
            panels.append([s, list(ids), [qq[k] for k in ids], values[offset:offset+120]])
    return panels


def meta(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':')) if data else ''


def panels():
    return dict(enumerate(build(), 1))


def present(items, start, end):
    for i in range(start, end+1):
        s, _, qs, rows = items[i]
        common = set(r[1] for r in rows)
        info = next(iter(common)) if len(common) == 1 else ''
        print(f'#{i} {s} ({len(rows)}) ' + ' | '.join(qs) + ' ' + info)
        prev = ''
        for j, (t, facts, _) in enumerate(rows, 1):
            t = t.replace('\n', '↵').replace('\r', '␍')
            # Lossless prefix display, ~N is N characters shared with the previous title.
            prefix = os.path.commonprefix((prev, t))
            short = len(prefix)
            if short >= 14 and len(rows) >= 5 and (j-1) % 12:
                new = prefix.rfind(' ') + 1
                if short-new < 6 and new >= 12:
                    short = new
                value = '~' + str(short) + ':' + t[short:]
            else:
                value = t
            print(f'{j} {value}' + (' ' + facts if facts != info else ''))
            prev = t


def indices(key):
    for term in key.split(','):
        ends = list(map(int, term.split('-')))
        assert 1 <= len(ends) <= 2 and 0 < ends[0] <= ends[-1], term
        yield from range(ends[0], ends[-1]+1)


def judgments(items, log=LOG):
    seen = {}
    if not log.exists():
        return seen
    for line_no, line in enumerate(log.read_text().splitlines(), 1):
        if line.startswith('#') or not line.strip():
            continue
        spec, note = line.split(' ', 1)
        key, base, *choices = spec.split('/')
        for p in indices(key):
            assert p not in seen, ('duplicate', line_no, p)
            shop, ids, queries, rows = items[p]
            labels = [base] * len(rows)
            overrides = set()
            for choice in choices:
                selector, code = choice.split('=')
                for j in indices(selector):
                    assert 0 < j <= len(rows) and j not in overrides, (line_no, p, j)
                    overrides.add(j)
                    labels[j-1] = code
            assert note.strip() and all(len(code) == len(ids) and set(code) <= CODES.keys() for code in labels), (
                'bad code or column count', line_no, p, ids, labels[:3])
            seen[p] = (labels, note)
    return seen


def expand(items, seen):
    for p, (labels, note) in seen.items():
        shop, ids, queries, rows = items[p]
        for j, ((_, _, refs), codes) in enumerate(zip(rows, labels, strict=True), 1):
            for qid, code, entries in zip(ids, codes, refs, strict=True):
                for i in entries:
                    yield qid, i, p, j, code, note


def status(items):
    seen = judgments(items)
    missing = set(items) - set(seen)
    totals = Counter(code for n, i, p, j, code, note in expand(items, seen))
    print('panels', len(seen), '/', len(items), 'titles+context', sum(len(items[p][3]) for p in seen), '/',
          sum(len(t[3]) for t in items.values()), 'rows', totals.total(), 'undecided', totals['?'],
          'next', min(missing, default='done'))
    if not missing:
        labels = {(n, i) for n, i, *rest in expand(items, seen)}
        assert len(labels) == totals.total() == 65904
    return seen


if __name__ == '__main__':
    items = panels()
    if len(sys.argv) == 1:
        status(items)
    elif sys.argv[1] == 'view':
        for i in indices(sys.argv[2]):
            present(items, i, i)
    elif sys.argv[1] == 'stats':
        for p, (s, ids, qq, entries) in list(items.items())[:int(sys.argv[2])]:
            print(p, s, len(entries), '|'.join(qq))
    elif sys.argv[1] == 'append':
        old = LOG.read_text() if LOG.exists() else ''
        new = sys.stdin.read()
        if not new.endswith('\n'):
            new += '\n'
        candidate = RAW / 'work' / 'next.txt'
        candidate.write_text(old + new)
        judgments(items, candidate)
        with LOG.open('a') as f:
            f.write(new)
        status(items)
