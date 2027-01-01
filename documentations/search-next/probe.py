"""Loopback real searches. Persist public product fields only."""
import gzip
import json
import os
from pathlib import Path
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

URL = 'http://127.0.0.1:' + os.environ['REVIEW_PORT'] + '/search/'
OUT = Path(__file__).parent
queries = {"newton":["плита гефест 6100","плита gefest 6100"],"dns":["ноутбук асус вивобук","ноутбук ASUS Vivobook"],"mi":["Монитор Xiaomi Mi Gaming Monitor","Монитор Xiaomi Gaming Monitor"], "miramax":["Очиститель воздуха Xiaomi Mi Smart","Очиститель воздуха Xiaomi Smart","Сменные насадки Xiaomi MiJia"],"muzforte":["Акустическая гитара Yamaha FS-820","Yamaha FS-820"],"interfoto":["sony"],"mwi":["bambu"],"belkniga":["Гарри Поттер"],"multimart":["Монитор Samsung S32D604UAI","LS32D604UAIXCI"]}

queries['poolstore']=['Фильтр песочный Aquaviva HS1050','HS1050','Фильтр Aquaviva HS1050']

queries['santime']=['L4008','L4229-B','L4502-B']

def collect(shop):
    for query in queries[shop]:
        start=time.perf_counter()
        data=dict(shop=shop,query=query)
        try:
            r=requests.get(URL,params=dict(shops=shop,query=query,preview='true'),timeout=75)
            data.update(status=r.status_code)
            result=r.json()
            data.update(failed=result.get('failed_shops'),limited=result.get('limited_shops'),
                        pages=result.get('next_pages'),items=[
                            [x[k] for k in ('title','price','price_kind','matches_query')] for x in result['items']])
        except Exception as e:
            data['error']=type(e).__name__
        data['seconds']=round(time.perf_counter()-start,3)
        print(shop,query,len(data.get('items',[])),data.get('failed'),data.get('error'),flush=True)
        with gzip.open(OUT/(sys.argv[1]+'.jsonl.gz'),'at') as f:
            f.write(json.dumps(data,ensure_ascii=False)+'\n')
        time.sleep(1)

if __name__=='__main__':
    registry={s['id'] for c in requests.get(URL+'shops').json() for s in c['shops']}
    print(len(registry),queries.keys()-registry,flush=True)
    with ThreadPoolExecutor(1) as pool:
        list(pool.map(collect, [s for s in (sys.argv[2:] or queries) if s in registry]))
