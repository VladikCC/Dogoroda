"""Fresh detail checks after parser changes. Retain sanitized source fields only."""
import gzip
import json
import os
import time
from urllib.parse import urlsplit
from corpus import RAW, OUT, write
assert str(RAW / 'pgsocket') in os.environ['DATABASE_URL']
from parsers import SHOP_PARSERS

cases = {
    'silaby':['VCC8835V37/XEV','MJRQ4ZA/A','VCC8835V37/ZXY'],
    'zmfshop':['Мия сп место','Ева с боковым','Мия сп Кровать','раскладной Монреаль-3 Диван'],
    'zhuzhu':['pituso'],
}
rows=[]
for s,queries in cases.items():
    for idx,q in enumerate(queries):
        start = time.monotonic()
        try:
            products = SHOP_PARSERS[s](q)
            data = [[r.title, r.price, urlsplit(r.product_url).path, bool(r.img_url),r.facts] for r in products]
            with gzip.open(RAW/f'net/verified-{s}-{idx}.json.gz','wt') as f:
                json.dump([q,data], f, ensure_ascii=False)
            rows.append([s,q,len(data),sum(r[3] for r in data),sum((r[4] or {}).get('price_kind')=='on_order'
                                                                 for r in data),'',round(time.monotonic()-start,3)])
            print(s,q,len(data),[r[:2] for r in data[:2]],flush=True)
        except Exception as exc:
            rows.append([s,q,0,0,0,type(exc).__name__,round(time.monotonic()-start,3)])
        time.sleep(2)
write('verified-stores.csv','shop query items images on_order error seconds',rows)
