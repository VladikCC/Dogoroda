"""Replays all queries. Does not use prior decisions as gold labels."""
from collections import Counter
import json
import random
import sys
import time
from corpus import ROOT, RAW, OUT, snap, write
from grouping.search import title_matches
from grouping.best_offer import featured_groups
from grouping.models import OfferInput

sys.path.append(str(ROOT/'backend/tests'))
from benchmark_search import typo_cases

def trial(tag):
    rows = []
    rng = random.Random(147)
    start = time.perf_counter()
    for n, d in snap():
        q = d['q']
        if tag == 'enriched':
            from parsers.general_stores.pars_naskidke import SEARCH
            from parsers.appliances.pars_ucenenka import CONDITION
            from parsers.appliances.pars_btbu import SEARCH as USED
            conditions = {'naskidke': SEARCH.condition, 'btbu': USED.condition, 'ucenenka': CONDITION}
            for o in d['offers']:
                if o['shop'] in conditions:
                    o['facts'] = {**(o['facts'] or {}), 'condition': conditions[o['shop']]}
        flags = ''.join('1' if title_matches(q,t,category=c,extra=e) else '0' for s,t,c,e,_ in d['checks'])
        offers = [OfferInput(**r) for r in d['offers']]
        options = {} if tag == 'base' else {'strict_variants': True}
        groups = featured_groups(q, offers, **options)
        members = [[g.best_offer_id, *g.other_offer_ids] for g in groups]
        ids = [i for g in members for i in g]
        assert len(set(ids)) == len(ids)
        prices = {r.id:r.price for r in offers}
        assert all(len(g)!=2 and [prices[i] for i in g]==sorted(prices[i] for i in g) for g in members)
        for order in [offers[::-1], rng.sample(offers, len(offers))]:
            assert featured_groups(q, order, **options) == groups, n
        rows.append((n,q,flags,members))
    elapsed = time.perf_counter()-start
    print(tag,len(rows),sum(i[2].count('1') for i in rows),sum(len(g)>1 for i in rows for g in i[3]),elapsed)
    labels = sum([json.loads(f.read_text()) for f in sorted((ROOT/'backend/tests/fixtures/search').glob('*.json'))], [])
    examples = []
    for q,t,e,s in labels:
        for kind,batch in [('original', [(q,t,e,s)]), ('typo', typo_cases([(q,t,e,s)]))]:
            for typo,*_ in batch:
                examples.append([kind,q,typo,t,e,s,title_matches(typo,t)])
    (RAW/'work'/f'{tag}.json').write_text(json.dumps((rows,examples,elapsed),ensure_ascii=False))


def compare():
    (old, samples, t0),(now, tested, t1) = [json.loads((RAW/'work'/f'{tag}.json').read_text()) for tag in ('base','new')]
    def changes():
        for a,b in zip(old,now,strict=True):
            assert a[:2]==b[:2] and len(a[2])==len(b[2])
            yield (*a[:2],len(a[2]),a[2].count('1'),b[2].count('1'),
                   ','.join(str(i) for i,(x,y) in enumerate(zip(a[2],b[2]),1) if x!=y),
                   json.dumps(a[3]),json.dumps(b[3]))
    write('replay.csv','q_id query checks before after changed_ids featured_before featured_after', changes())
    rows = []
    for a,b in zip(samples,tested,strict=True):
        assert a[:-1]==b[:-1]
        rows.append([*a,b[-1]])
    write('examples.csv.gz','type source query title expected shop before after', rows)
    print(Counter((a[0],a[4],a[-2],a[-1]) for a in rows))
    print('seconds', t0,t1)


if __name__ == '__main__':
    if sys.argv[1] == 'compare':
        compare()
    else:
        trial(sys.argv[1])
