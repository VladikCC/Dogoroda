"""Public catalog metadata, no customer, session or cart attributes."""
import json
from time import sleep
from urllib.parse import urljoin, urlsplit
from bs4 import BeautifulSoup
import requests
from corpus import OUT, RAW
from desk import judgments, panels
from parsers.core import HEADERS
from parsers.books_and_stationery.pars_belkniga import SEARCH

folder = RAW / 'net' / 'editions'
folder.mkdir(exist_ok=True)
items = panels()
links = {}
for p,(codes,_) in judgments(items).items():
    shop,_,qs,rows = items[p]
    if shop!='belkniga': continue
    for (title,_,_),code in zip(rows,codes):
        for q,c in zip(qs,code):
            if c=='?': links.setdefault(q,set()).add(title)
results = {}
for j,(q,wanted) in enumerate(links.items()):
    path = folder / (q.encode().hex()+'.json')
    if not path.exists():
        r=requests.get('https://belkniga.by/search/',params={'q':q},headers=HEADERS,timeout=15)
        r.raise_for_status()
        records=[]
        for card in BeautifulSoup(r.content,'lxml').select('.catalog_item_wrapp'):
            a=card.select_one('.item-title a[href]')
            if not a: continue
            url=urljoin(r.url,a['href']).split('?')[0]
            if urlsplit(url).hostname!='belkniga.by':continue
            props={k.get_text(strip=True):v.get_text(' ',strip=True)
                   for t in card.select('.properties__item')
                   if (k:=t.select_one('.properties__title')) and (v:=t.select_one('.properties__value'))
                   and k.get_text(strip=True) in ('Автор','ISBN','Издательство')}
            records.append([a.get_text(' ',strip=True),url,props])
        path.write_text(json.dumps(records,ensure_ascii=False))
        sleep(1.5)
    results[q]=[r for r in json.loads(path.read_text()) if r[0] in wanted]
    print(q, 'unlocated',wanted-set(r[0] for r in results[q]))
    for t,u,a in results[q]: print(t,a.get('Автор'),u.split('/')[-2])
(OUT/'editions.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
