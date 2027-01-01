"""Document the scope of identity evidence for every offer, separately from relevance."""
import csv
import gzip
import json
from collections import Counter
from corpus import OUT, read, snap, write


def report():
    supplemental = {}
    visited = {}
    for case,n,q,ids,approved,reason in read('word-sets', OUT):
        members = json.loads(ids)
        for i in members:
            visited[int(n),i] = case
            if approved == 'True':
                supplemental[int(n),i] = set(members)
    with gzip.open(OUT/'membership.csv.gz','rt',encoding='utf-8-sig') as f:
        review = {(int(r['q_id']),int(r['id'])):r for r in csv.DictReader(f, delimiter=';')}
    rows = []
    for (n,d),trial in zip(snap(),read('api-replay',OUT),strict=True):
        assert str(n) == trial[0]
        groups = [g for g in json.loads(trial[-1]) if len(g)>=3]
        for o in d['offers']:
            i = o['id']
            facts = o['facts'] or {}
            key = n,i
            record = review[key]
            actual = next((g for g in groups if i in g), [])
            if key in supplemental:
                assert supplemental[key] == set(actual)
                status = 'verified_after'
            elif record['approved_group']:
                status = 'reviewed_group'
            elif len(d['offers']) < 3:
                status = 'below_three'
            elif facts.get('variant_scope'):
                status = 'variant_not_fixed'
            elif facts.get('price_kind') in ('from','with_logistics'):
                status = 'price_terms'
            elif facts.get('condition') == 'used':
                status = 'individual_condition'
            elif record['reviewed_sets'] or key in visited:
                status = 'candidate_no_proof'
            else:
                status = 'no_verified_triple'
            assert bool(actual) == (status in ('verified_after','reviewed_group'))
            rows.append([n,d['q'],i,o['shop'],o['title'],record['decision'],status,record['reviewed_sets'],
                         visited.get(key,''),json.dumps(actual),json.dumps(facts,ensure_ascii=False)])
    assert len(rows) == len(review) == 18658
    write('offer-status.csv.gz','q_id query id shop title relevance identity_status candidates word_case actual_group facts',rows)
    print(Counter(r[6] for r in rows))


if __name__ == '__main__':
    report()
