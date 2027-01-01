"""Cross-check primary-card eligibility and minimum using separately reviewed semantic labels."""
from collections import Counter
import csv
import gzip
import json
import sys
from corpus import OUT, RAW, write, snap
from grouping.best_offer import matches_query
from grouping.models import OfferInput


def collect(tag):
    out=[]
    with gzip.open(OUT/'reviewed.csv.gz','rt',encoding='utf-8-sig') as f:
        labels={(int(r['q_id']),-int(r['signed_id'])):r for r in csv.DictReader(f,delimiter=';') if int(r['signed_id'])<0}
    trials=json.loads((RAW/'work'/f'{tag}.json').read_text())[0]
    for (n,d),trial in zip(snap(),trials,strict=True):
        assert trial[:2]==[n,d['q']]
        offers=[o for o in d['offers'] if matches_query(d['q'],OfferInput(**o))]
        winner=None
        if offers:
            winner=min(offers,key=lambda o:(o['price'],o['shop'],o['url'],o['id']))
            assert trial[3][0][0]==winner['id']
        r=labels[n,winner['id']] if winner else None
        out.append([n,d['q'],len(offers),winner and winner['id'],winner and winner['price'],
                    r and r['decision'],r and r['best_by_meaning'],r and r['title']])
    print(tag,Counter(row[6] for row in out))
    write('primary-'+tag+'.csv','q_id query eligible winner price decision best_by_meaning title',out)


if __name__=='__main__':
    collect(sys.argv[1])
