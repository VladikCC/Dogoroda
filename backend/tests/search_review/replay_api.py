"""Round-trip frozen, anonymised offers through private PostgreSQL and the real grouping endpoint.

No store parser is replaced. This covers the persistence-to-grouping segment only.
"""
import json
import os
import time
import requests
from corpus import RAW, OUT, snap, write, read

assert str(RAW/'pgsocket') in os.environ['DATABASE_URL']
from database.db_config import save_products, init_db
from grouping.api import offer_revision


def run():
    init_db()
    session=requests.Session()
    url=f"http://127.0.0.1:{int(os.environ['REVIEW_PORT'])}/search/group"
    summary=[]
    for (n,d),source in zip(snap(),read('replay',OUT),strict=True):
        assert str(n)==source[0]
        before=time.monotonic()
        offers=d['offers']
        rows=save_products([dict(title=o['title'],shop_name=o['shop'],shop_product_id=str(o['id']),
                                 facts=o['facts'],price=o['price'],currency=o['currency'],
                                 product_url=f"https://audit.invalid/{n}/{o['url']}") for o in offers])
        local={}
        for o,r in zip(offers,rows,strict=True):
            assert (r.title,r.shop_name,r.price,r.facts,r.currency)==(o['title'],o['shop'],o['price'],o['facts'],o['currency'])
            local[r.id]=o['id']
        assert len(local)==len(rows)
        stored=time.monotonic()
        refs=[{'id':r.id,'revision':offer_revision(r)} for r in reversed(rows)]
        resp=session.post(url,json={'query':d['q'],'strict_variants':True,'offers':refs},timeout=30)
        resp.raise_for_status()
        result=resp.json()
        assert not result['unresolved_ids']
        groups=[[local[g['best_offer_id']],*(local[i] for i in g['other_offer_ids'])] for g in result['featured']]
        assert all(len(g)!=2 for g in groups)
        assert groups==json.loads(source[-1]),n
        summary.append([n,d['q'],len(offers),len(local),len(refs),sum(len(g)>1 for g in groups),
                        round(1000*(stored-before),2),round(1000*(time.monotonic()-stored),2),json.dumps(groups)])
    write('api-replay.csv','q_id query original saved resolved groups db_ms api_ms featured',summary)
    print(len(summary),sum(x[3] for x in summary),sum(x[5] for x in summary))


if __name__=='__main__':
    run()
