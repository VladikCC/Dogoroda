"""Consolidate prior observations, without issuing requests or inferring semantic labels."""
from collections import Counter, defaultdict
import csv
import gzip
import json
from statistics import median, quantiles
from corpus import OUT, read, write, snap


def prices():
    # One-based records in the fixed price-review table. Do not extrapolate to other products.
    notes = [
        ([1, 4, 11, 12, 26, 27, 28, 30], 'different_visit',
         'Цена при отдельном посещении другая. Нужна синхронная запись карточки и выдачи для того же варианта.'),
        ([2, 3], 'multiple', 'В исходной выдаче сумма совпала. Страница с TOVID содержит много цен.'),
        ([5, 6], 'visible', 'Метаданные в копейках, на странице цена в рублях.'),
        ([7, 8], 'redirect', 'Ответ 301. Цена после перенаправления не подтверждена.'),
        ([9, 10], 'visible', 'Цена видна, поле метаданных относится к другой сумме.'),
        ([13, 14], 'terms', 'Цена без обязательств на 99 BYN выше цены с обязательствами.'),
        ([15], 'unavailable', 'Не удалось прочитать цену из-за ошибки HTTP.'),
        ([16, 17], 'visible', 'Дробный остаток в метаданных меньше копейки.'),
        ([18, 19, 24, 25], 'visible', 'Отображаемая цена включает НДС, в метаданных сумма без НДС.'),
        ([20, 33, 34, 35], 'visible', 'Витрина показывает целые рубли, метаданные содержат дробную часть.'),
        ([21, 29], 'multiple', 'Несколько цен. Нужна однозначная связь блока с вариантом товара.'),
        ([22, 23], 'visible', 'При повторе цена в метаданных и на витрине совпала.'),
        ([31, 32], 'visible', 'В метаданных цена до скидки. Отображается сниженная цена.'),
    ]
    reviewed = {idx: (status, note) for indices, status, note in notes for idx in indices}
    data = list(read('price-review', OUT))
    assert [r[0] for r in data] == (
        'ami delovoy delovoy dns hobbygames hobbygames igadget igadget isu isu itmarket ladybug life life '
        'mobistock muzzone muzzone officeton officeton oro prozakaz santime santime seviar seviar shopby '
        'strelaonline strelaonline tecno tehnobars time time zasvetom zasvetom zasvetom').split()
    assert len(reviewed) == len(data)
    write('price-decisions.csv', 'id shop query title saved url source result evidence',
          ([i, *r[:5], 'recovered' if i > 32 else 'storefront', *reviewed[i]] for i, r in enumerate(data, 1)))
    print('prices', Counter(x[0] for x in reviewed.values()))


def stores():
    data = defaultdict(Counter)
    for name in ('live', 'expanded'):
        for shop, q, error, checks, _, saved, *_ in read(name, OUT):
            data[shop].update({name: 1, name+'_error': int(bool(error)), name+'_saved': int(saved)})
    assert len(data) == 234 and min(r['live'] for r in data.values()) >= 2
    for name in ('listings','pages','woo','storefront','recovered-sources'):
        for r in read(name, OUT):
            data[r[0]][name] += 1
            if name == 'storefront':
                data[r[0]]['seen'] += int(r[-1] == 'seen')
    retry = defaultdict(list)
    for name in ('retry-site', 'mobistock', 'reopened', 'final-stock'):
        for d in map(json.loads, (OUT/f'browser-{name}.jsonl').read_text().splitlines()):
            assert d['api'] == d['dom'] and d['equal'] and not any(
                d[k] for k in ('errors','inversions','overflow','unresolved'))
            shop, = d['shops']
            retry[shop].append([d['query'],d['api'],d['status'],name])
    results = []
    fields = 'live live_error live_saved expanded expanded_error expanded_saved listings pages woo storefront seen recovered-sources'
    for s, run, query, w, api, dom, eq, groups, status, inv, overflow, unknown, _, error, _ in read('site-coverage', OUT):
        assert api == dom and eq == 'True' and not error and inv == unknown == '0' and overflow == 'False'
        outcome = ('partial' if int(api) else 'error') if status == 'shopsFailed' else ('ok' if int(api) else 'empty')
        any_result = bool(int(api) or any(t[1] for t in retry[s]))
        results.append([s, *(data[s][k] for k in fields.split()), run, query, w, api, dom, groups, outcome,
                        json.dumps(retry[s], ensure_ascii=False), any_result])
    assert len(results) == len(data) == 235
    write('store-summary.csv', 'shop '+fields+' browser_run query width api dom groups status retries browser_found', results)
    print('browser', Counter(r[-3] for r in results), sum(int(r[-6]) for r in results), [r[0] for r in results if not r[-1]])


def remaining():
    with gzip.open(OUT/'reviewed.csv.gz','rt',encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f, delimiter=';'))
    assert len(rows) == 65904 and all(r['decision'] for r in rows)
    fields = 'q_id query signed_id shop title context panel row decision reason show before after'
    pending = []
    changes = Counter()
    for r in rows:
        if r['after'] and r['show'] and r['before'] != r['after']:
            changes['gain' if r['after'] == r['show'] else 'regression'] += 1
        if not r['show'] or (r['after'] and r['after'] != r['show']):
            outcome = 'unknown' if not r['show'] else 'FP' if r['after'] == 'True' else 'FN'
            pending.append([outcome, *(r[k] for k in fields.split())])
    write('remaining.csv','result '+fields,pending)
    print('decisions', Counter(r[0] for r in pending), changes)
    api = list(read('api-replay',OUT))
    for (n,d),r,trial in zip(snap(), api, read('replay',OUT), strict=True):
        assert int(r[0]) == n and len(d['offers']) == int(r[2]) == int(r[3]) == int(r[4])
        assert r[-1] == trial[-1]
    for i in [6,7]:
        times = [float(r[i]) for r in api]
        print('db_ms' if i == 6 else 'api_ms', median(times), quantiles(times,n=100)[94])


if __name__ == '__main__':
    prices()
    stores()
    remaining()
