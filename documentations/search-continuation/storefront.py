"""Read-only comparison of public catalogues, excluding headers, cookies and URL parameters."""
import json
import time
from pathlib import Path
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
import requests
from parsers.core import HEADERS

def collect(url, params, selector):
    start=time.monotonic()
    report=dict(site=urlsplit(url).hostname,query=next(iter(params.values())))
    try:
        r=requests.get(url, params=params, headers=HEADERS, timeout=(3,10))
        report.update(seconds=round(time.monotonic()-start,3),status=r.status_code,
                      redirects=len(r.history),bytes=len(r.content),host=urlsplit(r.url).hostname)
        if r.ok:
            soup=BeautifulSoup(r.content,'lxml')
            nodes=soup.select(selector)
            if report['site']=='1k.by':
                report.update(priced=len(soup.select('.prod .money__val')), unavailable=sum('нет в продаже' in el.get_text(' ',strip=True) for el in soup.select('.prod')))
            report.update(count=len(nodes),titles=[a.get_text(" ",strip=True)[:110] for a in nodes[:4]],
                          heading=soup.h1 and soup.h1.get_text(' ',strip=True)[:110])
    except requests.RequestException as e:
        report.update(error=type(e).__name__)
    print(json.dumps(report,ensure_ascii=False),flush=True)
    time.sleep(2)

for q in ('часы casio','Casio G-Shock','холодильник атлант'):
    collect('https://1k.by/products/search',dict(s_keywords=q),'.prod__link')
collect('https://belkniga.by/search/',dict(q='Пушкин'), '.catalog_item_wrapp .item-title a')
collect('https://mersi.by/catalog/search/result',dict(search='тахта',setsearchdata=1), '.product_item_title')
collect('https://eurotechnika.by/catalog/',dict(q='Индукционная панель Bosch'), '.catalog_item .item-title a')
