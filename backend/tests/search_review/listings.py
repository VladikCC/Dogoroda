"""Look for sibling cards outside the configured selector and for unvisited pages."""
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict, Counter
import gzip
import json
import re
import time
from urllib.parse import urlsplit, parse_qsl
import requests
from bs4 import BeautifulSoup
from corpus import RAW, OUT, read, write
from parsers import SHOP_PARSERS
from parsers.core import HEADERS, parse_html_shop, html_search_products
from storefront import safe

folder = RAW/'net/listings'
folder.mkdir(exist_ok=True)
page_key = re.compile('^(?:page|p|PAGEN_\\d+|pageNumber|PAGEN|page_num|offset|start|pagenum)$',re.I)


def capture(shop,cfg,q):
    query=q.encode(cfg.query_encoding) if cfg.query_encoding else q
    source=requests.get(cfg.url,params={**dict(cfg.params),cfg.query_param:query},headers=HEADERS,timeout=12)
    source.raise_for_status()
    soup=BeautifulSoup(source.content,'lxml',from_encoding=source.encoding if 'charset' in source.headers.get('Content-Type','') else None)
    cards=soup.select(cfg.cards)
    outside=[]
    selector=cfg.cards.split()[-1]
    if cards and re.fullmatch(r'\.[\w-]{5,}', selector):
        selected={id(x) for x in cards}
        for c in soup.select(selector):
            if id(c) not in selected and c.select_one(cfg.title_link):
                outside.append(safe(c.select_one(cfg.title_link).get_text(' ',strip=True)))
    pagers=set()
    for a in soup.select('a[href]'):
        parts=urlsplit(a['href'])
        for k,v in parse_qsl(parts.query):
            if page_key.match(k) and v.isdigit() and int(v)>1:
                pagers.add((k,v))
        if a.get('rel')==['next']:
            pagers.add(('next',parts.path[:100]))
    selectors=(cfg.prices,) if isinstance(cfg.prices,str) else cfg.prices
    raw=[]
    for c in cards:
        link=c.select_one(cfg.title_link) if cfg.title_link!=':scope' else c
        price=[safe(x.get(cfg.price_attr or 'content',x.get_text(' ',strip=True))) for p in selectors for x in c.select(p)]
        raw.append([safe(link.get_text(' ',strip=True)) if link else '',
                    urlsplit(link.get('href','')).path if link else '',price,safe(c.get_text(' ',strip=True))])
    products=html_search_products(shop,cfg,q,soup,source.url,True,10)
    return dict(cards=raw,other=outside,pages=sorted(pagers),status=source.status_code,
                results=[[safe(p['title']),p['price'],urlsplit(p['product_url']).path,p['facts']] for p in products])


def check(shop):
    cfg=SHOP_PARSERS[shop].args[1]
    rows=[]
    for j,q in enumerate(plan[shop]):
        path=folder/f'{shop}-{j}.json.gz'
        if path.exists() and (shop=='bymed' or json.load(gzip.open(path))['error']):
            path=folder/f'{shop}-{j}-checked.json.gz'
        if path.exists():
            d=json.load(gzip.open(path))
            assert d['query']==q
        else:
            d=dict(query=q,status='',error='',cards=[],other=[],pages=[],results=[])
            try:
                d.update(capture(shop,cfg,q))
            except Exception as e:
                d['error']=type(e).__name__
                if isinstance(e,requests.HTTPError):
                    d['status']=e.response.status_code
            with gzip.open(path.with_suffix('.tmp'),'wt') as f:
                json.dump(d,f,ensure_ascii=False)
            path.with_suffix('.tmp').replace(path)
            time.sleep(2)
        rows.append([shop,q,d['status'],d['error'],len(d['cards']),len(d['other']),len(d['results']),
                     sum((o[-1] or {}).get('price_kind')=='on_order' for o in d['results']),json.dumps(d['pages'])])
        if d['status'] in (403,429):
            break
    return rows


if __name__=='__main__':
    plan=defaultdict(list)
    blocked={s for s,q,e,*rest in read('expanded',OUT) if e and '429' in rest[-1]}
    for s,q,e,checks,_,count,*r in sorted(read('live',OUT),key=lambda row:-int(row[3])):
        p=SHOP_PARSERS[s]
        if (s not in blocked and getattr(p,'func',None)==parse_html_shop and p.args[1].method=='GET'
                and not e and int(checks) and len(plan[s])<2):
            plan[s].append(q)
    plan['bymed']=['щиток','Тонометр автоматический PIC','Тонометр автоматический PIC Solution']
    plan['timy']=['orient','FAB04004B']
    plan['office']=['Степлер Attache Economy','Антистеплер Attache Economy']
    with ThreadPoolExecutor(7) as pool:
        rows=[row for batch in pool.map(check,sorted(plan)) for row in batch]
    write('listings.csv','shop query status error cards siblings selected on_order pages',rows)
    print(len(plan),len(rows),Counter(r[3] for r in rows),sum(r[-1]!='[]' for r in rows))
