"""Re-use PostgreSQL replay with a private socket and independent strict results."""
import os
from pathlib import Path
import tempfile
from urllib.parse import parse_qs,urlsplit
from corpus import read,write
dest=Path(__file__).resolve().parent
db=urlsplit(os.environ['DATABASE_URL'])
socket_dir=Path(parse_qs(db.query)['host'][0]).resolve()
assert db.netloc=='' and db.path=='/postgres' and socket_dir.parent==Path(tempfile.gettempdir())
assert (socket_dir/'db/PG_VERSION').is_file() and (socket_dir/'.s.PGSQL.55493').is_socket()
import json, time, requests
from corpus import snap
from database.db_config import save_products, init_db
from grouping.api import offer_revision


def run():
    init_db()
    session=requests.Session()
    url=f"http://127.0.0.1:{int(os.environ['REVIEW_PORT'])}/search/group"
    summary=[]
    for (n,d),source in zip(snap(),read('final-groups',Path(os.environ['REF'])),strict=True):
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
    write(os.environ['OUTNAME']+'.csv','q_id query original saved resolved groups db_ms api_ms featured',summary,dest)
    print(len(summary),sum(x[3] for x in summary),sum(x[5] for x in summary))


if __name__=='__main__':
    run()
