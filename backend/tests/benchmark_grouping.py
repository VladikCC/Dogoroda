"""Offline evaluation. Run from the project root with PYTHONPATH=backend."""
from collections import defaultdict
from itertools import combinations
from math import ceil
import platform
from statistics import median
from time import perf_counter
import tracemalloc

from grouping import group_products, OfferInput
from grouping.attributes import build_profile
from grouping.candidates import CandidateIndex, Stats
from grouping.engine import price_key
from grouping.normalize import normalize_title
from test_grouping_cases import cases


def quality(name, rows):
    inputs = [OfferInput(r['id'], r['title'], r['price'], shop=r['shop'], facts=r.get('facts')) for r in rows]
    labels = {r['id']: r['group'] for r in rows if r['confidence'] == 'reviewed'}
    groups = group_products(inputs)
    predicted, candidates = set(), set()
    correct = mixed = singles = 0
    index = CandidateIndex(Stats())
    prices = {offer.id: price_key(offer) for offer in inputs}
    for offer in inputs:
        p = build_profile(offer)
        for other in index.lookup(p):
            candidates.add(tuple(sorted((offer.id, other))))
        index.add(p, offer.id)
    for g in groups:
        ids = [g.best_offer_id, *g.other_offer_ids]
        correct += min(ids, key=prices.get) == g.best_offer_id
        singles += len(ids) == 1
        known = sorted(x for x in ids if x in labels)
        mixed += len({labels[i] for i in known}) > 1
        predicted.update(combinations(known, 2))
    truth = {(i, j) for i, j in combinations(sorted(labels), 2) if labels[i] == labels[j]}
    tp = len(predicted & truth)
    print(name, f'reviewed={len(labels)}/{len(rows)} TP={tp} FP={len(predicted - truth)} FN={len(truth - predicted)}',
          'precision=', round(tp / len(predicted), 4) if predicted else None,
          'recall=', round(tp / len(truth), 4) if truth else None,
          f'missed by index={len(truth - candidates)}/{len(truth)}',
          f'singletons={singles}/{len(groups)} mixed={mixed} minima={correct}/{len(groups)}')


def workload(name, n):
    def title(i):
        if name == 'mixed':
            return (f'Смартфон Samsung Galaxy S{i//4} 8/256 black',
                    f'Samsung Galaxy S{i//4} 8GB/256GB черный',
                    f'Наушники Sony WH-{i//4}XM5', f'LEGO Technic {10000+i//4}')[i % 4]
        if name == 'similar':
            return f'Nothing Phone 3a 8/256 black ревизия {i}'
        if name == 'identical':
            return 'Nothing Phone 3a 8/256 black'
        return f'Подарок {i} с узором'
    return [OfferInput(i, title(i), 100 + i % 7, shop=str(i % 234), url=str(i)) for i in range(n)]


def benchmark(name, n, repeats=20):
    rows = workload(name, n)
    normalize_title.cache_clear()
    stats = Stats()
    start = perf_counter()
    groups = group_products(rows, stats=stats)
    cold = (perf_counter() - start) * 1000
    assert sum(g.offers_count for g in groups) == n
    times = []
    for _ in range(repeats):
        start = perf_counter()
        group_products(rows)
        times.append((perf_counter() - start) * 1000)
    tracemalloc.start()
    group_products(rows)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(name, n, f'cold={cold:.1f} median={median(times):.1f} p95={sorted(times)[ceil(.95 * repeats)-1]:.1f} ms',
          f'peak={peak / 1024**2:.2f} MiB groups={len(groups)}', stats, flush=True)


if __name__ == '__main__':
    print(platform.python_version(), platform.machine())
    for name in ('cases', 'holdout'):
        by_kind = defaultdict(list)
        for row in cases(name):
            by_kind[build_profile(OfferInput(row['id'], row['title'], row['price'])).kind].append(row)
        quality(name, cases(name))
        for kind, rows in by_kind.items():
            quality(kind, rows)
    for n in (1000, 5000):
        for name in ('mixed', 'similar', 'identical', 'unknown'):
            benchmark(name, n)
