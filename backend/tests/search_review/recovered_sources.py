"""Revisit three initially inaccessible sources. Do not retry TLS errors in the same run."""
import json
import gzip
import time
from urllib.parse import urljoin, urlsplit
from concurrent.futures import ThreadPoolExecutor
from listings import SHOP_PARSERS, capture, requests
from corpus import RAW, write
from storefront import acquire

folder=RAW/'net/recovered-sources'
folder.mkdir(exist_ok=True)


def inspect(item):
    shop,queries=item
    cfg=SHOP_PARSERS[shop].args[1]
    out=[]
    for n,q in enumerate(queries):
        path=folder/f'{shop}-{n}.json.gz'
        if path.exists():
            d=json.load(gzip.open(path))
        else:
            d=dict(query=q,status='',cards=[],results=[],detail=[],error='')
            try:
                d.update(capture(shop,cfg,q))
                if d['results']:
                    title,price,slug,_=d['results'][0]
                    target=urljoin(cfg.url,slug)
                    if urlsplit(target).hostname==urlsplit(cfg.url).hostname:
                        time.sleep(2)
                        d['detail']=[title,price,target,*acquire(target)]
            except requests.RequestException as exc:
                d['error']=type(exc).__name__
                if exc.response is not None:
                    d['status']=exc.response.status_code
            with gzip.open(path,'wt') as f:
                json.dump(d,f,ensure_ascii=False)
            time.sleep(2)
        out.append([shop,q,d['status'],d['error'],len(d['cards']),len(d['results']),json.dumps(d['detail'],ensure_ascii=False)])
        if d['error']:
            break
    return out


if __name__=='__main__':
    plan={'zasvetom':['люстра','бра','торшер'],'kseon':['ноутбук','принтер']}
    with ThreadPoolExecutor(3) as pool:
        out=[r for rows in pool.map(inspect,plan.items()) for r in rows]
    write('recovered-sources.csv','shop query status error first_page kept detail',out)
    print([r[:6] for r in out])
