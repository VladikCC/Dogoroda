"""Resolve negative detail lookups with visible stock labels, without copying unrelated text."""
import json,re,time
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import requests
from bs4 import BeautifulSoup
from parsers.core import HEADERS
from corpus import OUT, read, write
from storefront import safe

hosts={'600':'600.by','poolstore':'pool-store.by','penbox':'penbox.by'}
wanted={t for _,q,s,t,*_,reason,a,b in read("reconciliation",OUT)
        if reason=='no_detail_offer' or a.startswith('https://')}
paths=defaultdict(dict)
for s,q,i,t,path,*_ in read("detail-gaps",OUT):
    if t in wanted:
        paths[s][path]=t


def check(s):
    out=[]
    for path,t in paths[s].items():
        url='https://'+hosts[s]+path
        response=requests.get(url,headers=HEADERS,timeout=12)
        response.raise_for_status()
        soup=BeautifulSoup(response.content,'lxml')
        labels=[safe(txt) for txt in soup.stripped_strings if len(txt)<85 and re.search(
            r'налич|снят с|прода[нж]|закончил|по запросу|под заказ|\d+\.?\d* (?:руб\.|BYN)|уточн',txt,re.I)]
        out.append([s,t,url,json.dumps(labels[:10],ensure_ascii=False)])
        time.sleep(2)
    return out


if __name__=='__main__' and wanted:
    with ThreadPoolExecutor(3) as pool:
        out=[r for rows in pool.map(check,paths) for r in rows]
    write('detail-status.csv','shop title url labels',out)
