"""Look at the underlying pages where the indexed name had no matching priced offer."""
from details import sources
from corpus import OUT, RAW, write, read
from storefront import safe, inspect
from urllib.parse import urlsplit
from parsers.core import HEADERS, shop_url
from bs4 import BeautifulSoup
import requests
import gzip
import json
import time
from collections import defaultdict

wanted=defaultdict(set)
for n,q,s,t,seq,ids,stage,result,*_ in read('reconciliation',OUT):
    if s in sources and stage!='index_then_detail':
        wanted[s,q].add(t)
folder=RAW/'net/detail_gaps'
folder.mkdir(exist_ok=True)
cache={}
out=[]
for i,((s,q),titles) in enumerate(wanted.items()):
    path=folder/f'{s}-{i}.json.gz'
    if path.exists():
        records=json.load(gzip.open(path))
    else:
        base,key,selector=sources[s]
        fields={key:q}
        if s=='penbox':
            fields['id']=8
        page=requests.get(base,params=fields,headers=HEADERS,timeout=12)
        page.raise_for_status()
        soup=BeautifulSoup(page.content,'lxml')
        records=[]
        for idx,a in enumerate(soup.select(selector),1):
            title=a.get_text(' ',strip=True)
            if s=='600':
                title=title.partition(' - Ремонт')[0].partition('☎')[0].strip()
            link=shop_url('https://'+urlsplit(base).hostname+'/',a['href'],product=True)
            if title not in titles or not link or urlsplit(link).hostname!=urlsplit(base).hostname:
                continue
            if link not in cache:
                time.sleep(1.2)
                r=requests.get(link,headers=HEADERS,timeout=12)
                if r.status_code == 404:
                    cache[link]=[urlsplit(r.url).path,'404',{},0,[],[]]
                    records.append([idx,title,*cache[link]])
                    continue
                r.raise_for_status()
                doc=BeautifulSoup(r.content,'lxml')
                h,meta=inspect(r.content)
                cards=doc.select('.imProductListCard, .card .tovar2, [itemtype$="/Product"]')
                prices=[safe(x.get_text(' ',strip=True)) for x in doc.select(
                        '.imProductListPrice,.card .tovar2 strong,[class*="price"]')[:12]]
                cache[link]=[urlsplit(r.url).path,h,meta,len(cards),prices,
                             [safe(c.get_text(' ',strip=True)) for c in cards[:3]]]
            records.append([idx,title,*cache[link]])
        with gzip.open(path,'wt') as f:
            json.dump(records,f,ensure_ascii=False)
        time.sleep(1.5)
    out.extend([s,q,*r[:4],json.dumps(r[4],ensure_ascii=False),r[5],json.dumps(r[6],ensure_ascii=False)] for r in records)
write('detail-gaps.csv','shop query rank title path heading meta cards prices',out)
print(len(out))
