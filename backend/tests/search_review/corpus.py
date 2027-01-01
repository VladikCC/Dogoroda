"""Lossless crosswalk of the original rows. No production or reference matcher imports."""
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / 'documentations/search-audit-2026-12-29'
OUT = ROOT / 'documentations/search-review-2026-12-29'
RAW = Path.home() / 'chatgpt/buybye-search-2026-12-29'
ALIASES = {'sila.by': 'silaby', 'shop.by': 'shopby'}


def snap():
    with gzip.open(OLD / 'snapshot.jsonl.gz', 'rt', encoding='utf8') as f:
        yield from enumerate(map(json.loads, f), 1)


def read(name, folder=OLD):
    with (folder / (name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, delimiter=';')
        next(reader)
        yield from reader


def write(name, columns, rows, folder=OUT):
    dest = folder / name
    with (gzip.open if name.endswith('.gz') else open)(dest, 'wt', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(columns.split())
        for row in rows:
            w.writerow(["'" + s if isinstance(s, str) and s.lstrip().startswith(('=', '@', '+', '-'))
                        else s for s in row])


def unquote(text):
    return text[1:] if text.startswith("'") and text[1:].lstrip().startswith(('=', '@', '+', '-')) else text


def validate():
    counts = Counter()
    sources = defaultdict(list)
    for row in read('sources'):
        sources[int(row[0])].append(row)
    counts['shops'] = len({r[2] for rs in sources.values() for r in rs})
    counts['spelling_shop'] = sum(map(len, sources.values()))
    counts['errors'] = sum(r[3] not in ('пусто', 'есть товары') for rs in sources.values() for r in rs)
    counts['unique_queries'] = len({d['q'].casefold() for i, d in snap()})
    streams = queries, filters, offers, details, status = [
        read(k) for k in ('queries', 'filters', 'offers', 'semantic/decisions', 'semantic/queries')]
    byref, groups, old_groups, unclear, recovered = {}, {}, {}, defaultdict(list), []
    for n, d in snap():
        q = d['q']
        query, summary = next(queries), next(status)
        assert unquote(query[1]) == q == summary[1] and n == int(query[0]) == int(summary[0])
        assert all(unquote(s[1]) == q for s in sources[n])
        initial = sum(bool(c[-1]) for c in d['checks'])
        assert list(map(int, query[2:8])) == [
            len(sources[n]), sum(r[3] not in ('пусто', 'есть товары') for r in sources[n]),
            len(d['checks']), len(d['checks']) - initial, initial, len(d['offers'])]
        assert int(summary[2]) == len(d['checks']) and int(summary[7]) == len(d['offers'])
        counts.update(spellings=1, checks=len(d['checks']), saved=len(d['offers']),
                      initial_pass=initial, initial_reject=len(d['checks']) - initial,
                      snapshot_groups=len(d['groups']), without_checks=not d['checks'])
        for i, (s, title, cat, extra, before) in enumerate(d['checks'], 1):
            f, r = next(filters), next(details)
            assert [int(f[0]), unquote(f[1]), f[2], unquote(f[3]), int(f[4])] == [n, q, s, title, before]
            assert r[:6] == [str(n), q, 'отбор', str(i), s, title] and int(r[8]) == before
            counts['semantic_pass'] += int(r[9])
            if not before and int(r[9]):
                recovered.append([str(n), q, str(i), s, title])
            if r[6] == '?':
                unclear[n, q, s, title, r[7]].append('отбор ' + str(i))
        for o in d['offers']:
            f, r = next(offers), next(details)
            i = o['id']
            s, title = o['shop'], o['title']
            assert [int(f[0]), unquote(f[1]), int(f[2]), f[3], unquote(f[4]), float(f[5])] == [
                n, q, i, s, title, o['price']]
            assert r[:6] == [str(n), q, 'карточка', str(i), s, title]
            if r[6] == '?':
                unclear[n, q, s, title, r[7]].append('карточка ' + str(i))
            byref[n, i] = o['title'], o['price'], r[-1]
        old_groups[n] = d['groups']
        groups[n] = []
    assert all(next(it, None) is None for it in streams)
    assert recovered == [r[:5] for r in read('semantic/recovered')]
    assert [[str(n), q, s, t, why, ', '.join(v)] for (n, q, s, t, why), v in unclear.items()] == list(
        read('semantic/unclear'))
    for n, q, old, ids, same, full, price, title in read('semantic/groups'):
        n = int(n)
        if old:
            old_groups[n].remove(json.loads(old))
        if ids:
            ids = json.loads(ids)
            assert len(ids) >= 3 and all(byref[n, i][2] == str(ids[0]) for i in ids)
            assert min(byref[n, i][1] for i in ids) == float(price) == byref[n, ids[0]][1]
            groups[n].append(ids)
    assert not any(old_groups.values())
    counts.update(semantic_groups=sum(map(len, groups.values())), unclear=len(unclear), recovered=len(recovered),
                  unclear_rows=sum(map(len, unclear.values())), control=sum(1 for _ in read('control')))
    for n, q, ids, title, g in read('semantic/candidates'):
        n, ids = int(n), json.loads(ids)
        assert len(ids) >= 3 and title == byref[n, ids[0]][0]
        if g:
            assert any(set(m) == set(ids) for m in groups[n])
        counts['candidate_sets'] += 1
        counts['ungrouped_sets'] += not g
    counts['delta'] = counts['initial_pass'] - counts['saved']
    print(dict(counts))
    (OUT / 'inventory.json').write_text(json.dumps(counts, indent=2) + '\n')


def recover(path):
    # No headers, tracking values, credentials, cookies, user data or raw HTML are copied.
    def clean(s):
        return re.sub(r'☎.*', '', s).strip()
    metadata, stages, diff, counts, endpoints = [], [], [], Counter(), []
    with path.open() as f:
        for (n, d), history in zip(snap(), map(json.loads, f), strict=True):
            q = d['q']
            assert history['q'] == q
            check = iter(enumerate(d['checks'], 1))
            rows = {r['url']: r for r in history['offers']}
            assert len(rows) == len(d['offers'])
            ranks = dict(zip(sorted(rows), range(len(rows))))
            for r, o in zip(rows.values(), d['offers'], strict=True):
                assert clean(r['title']) == o['title'] and r['id'] == o['id'] and r['shop'] == o['shop']
                assert r['price'] == o['price'] and ranks[r['url']] == int(o['url'])
                assert {k: v for k, v in (r['facts'] or {}).items() if k != 'destination'} == (o['facts'] or {})
                # Retain only public paths. Some aggregators use tracking query parameters.
                url = urlsplit((r['facts'] or {}).get('destination', r['url']))
                if url.scheme in ('http', 'https') and url.hostname:
                    endpoints.append([n, r['id'], url.hostname, url.path if not re.search(
                        r'@|(?:\+|%2[Bb])375|[a-zA-Z0-9_-]{80}', url.path) else ''])
            for ds in history['ds']:
                s = ds['shop']
                metadata.append((n, s, len(ds['checks']), len(ds['rows']), ds.get('error', ''),
                                 json.dumps(ds['http']), len(ds['links'])))
                available, accepted = defaultdict(list), defaultdict(list)
                for r in ds['rows']:
                    available[clean(r['title'])].append(rows[r['product_url']]['id'])
                for label, yes, cat, ex in ds['checks']:
                    i, entry = next(check)
                    t = clean(label)
                    assert [s, t, cat, ex, yes] == entry, (n, i)
                    if yes:
                        accepted[t].append(i)
                for t in accepted.keys() | available.keys():
                    ids, checks = available[t], accepted[t]
                    counts['card_only'] += max(0, len(ids)-len(checks))
                    counts['extra_checks'] += max(0, len(checks)-len(ids))
                    for pos, i in enumerate(checks):
                        stages.append((n, s, i, ids[pos] if pos < len(ids) else '',
                                       ','.join(map(str, checks)), ','.join(map(str, ids))))
                    if len(checks) != len(ids):
                        diff.append((n, q, s, t, len(checks), len(ids), len(checks)-len(ids),
                                     ','.join(map(str, checks)), ','.join(map(str, ids))))
                        counts[s] += len(checks)-len(ids)
            assert next(check, None) is None
    write('history.csv', 'q_id shop checks saved error http_status_size link_labels', metadata)
    write('history_checks.csv.gz', 'q_id shop check_id paired_by_order all_checks_same_title all_offers_same_title',
          sorted(stages))
    write('delta.csv', 'q_id query shop title checks saved difference check_ids offer_ids', sorted(diff))
    write('paths.csv.gz', 'q_id offer_id host path', endpoints, RAW / 'work')
    print('Delta', len(diff), counts)


if __name__ == '__main__':
    validate()
    if len(sys.argv) > 1:
        recover(Path(sys.argv[1]))
