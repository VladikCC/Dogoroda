"""Re-read visible price blocks on product pages that differ from collected metadata."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import gzip
import json
import re
import time
from urllib.parse import urlsplit, urljoin
from bs4 import BeautifulSoup
import requests
from corpus import RAW, read, write, OUT
from storefront import safe, HEADERS, inspect

folder=RAW/'net/price_review'
folder.mkdir(exist_ok=True)
plan=defaultdict(list)
for row in read('storefront',OUT):
    if row[-1]=='different':
        plan[row[0]].append(row)
for shop,q,_,_,_,_,data in read('recovered-sources',OUT):
    if (product:=json.loads(data)):
        title,p,url,status,path,h,m,_=product
        plan[shop].append([shop,q,0,title,p,url,status,path,h,json.dumps(m),'new'])


def check(s):
    out=[]
    for i,(_,q,_,title,amount,url,*_) in enumerate(plan[s]):
        path=folder/f'{s}-{i}.json.gz'
        if path.exists():
            out.append(json.load(gzip.open(path)))
            continue
        if s=='delovoy':
            links=json.load(gzip.open(RAW/f'net/delovoy-{q}.json.gz'))
            for markup,_ in links:
                a=BeautifulSoup(markup,'lxml').a
                if a.get_text(strip=True)==title.replace(' ','') or a.get_text().strip()==title:
                    url=urljoin(url,a['href'])
                    break
        target=urlsplit(url)
        assert target.hostname.endswith('.by') and (not target.query or re.fullmatch('TOVID=[0-9]+',target.query))
        try:
            r=requests.get(url,headers=HEADERS,timeout=12,allow_redirects=False)
            r.raise_for_status()
            h,fields=inspect(r.content)
            soup=BeautifulSoup(r.content,'lxml')
            labels=[]
            for tag in soup.select('[class*="price"], [class*="Price"],[itemprop="price"]'):
                text=safe(tag.get_text(' ',strip=True))
                if (not re.search(r'\d',text) or text in labels or len(text)>90
                        or tag.name in ('script','style') or re.search('телефон|375|[+@]',text,re.I)):
                    continue
                labels.append(text)
                if len(labels)>=10:
                    break
            result=[s,q,title,amount,url,r.status_code,h,json.dumps(fields.get('price')),json.dumps(labels,ensure_ascii=False)]
        except requests.RequestException as e:
            result=[s,q,title,amount,url,type(e).__name__,'','','']
        with gzip.open(path,'wt') as f:
            json.dump(result,f,ensure_ascii=False)
        out.append(result)
        time.sleep(2)
    return out


if __name__=='__main__':
    with ThreadPoolExecutor(4) as pool:
        out=[r for rows in pool.map(check,plan) for r in rows]
    write('price-review.csv','shop query title saved url status heading prices price_blocks',out)
    print(len(out))
