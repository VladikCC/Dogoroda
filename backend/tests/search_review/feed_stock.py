"""Cross-check raw stock enum values against price and action in the product view."""
from corpus import RAW, write
from storefront import safe, HEADERS, inspect
from urllib.parse import urljoin, urlsplit
from bs4 import BeautifulSoup
import gzip
import json
import requests
import time

folder = RAW/'net/texnomir'
rows = []
for shop,base,i in [('tecno','https://www.tecno.by',1),('timeshop','https://time-shop.by',0)]:
    data = json.load(gzip.open(folder/f'{shop}-{i}.json.gz'))
    for state in (0,2,1):
        row = next((r for r in data if r.get('stock')==state),None)
        if not row:
            continue
        path = folder/f'{shop}-state{state}.json.gz'
        if path.exists():
            rows.append(json.load(gzip.open(path)))
            continue
        url = urljoin(base,row['productUrl'])
        assert urlsplit(url).hostname == urlsplit(base).hostname
        r = requests.get(url,headers=HEADERS,timeout=12,allow_redirects=False)
        heading,fields = inspect(r.content)
        soup=BeautifulSoup(r.content,'lxml')
        labels = list(dict.fromkeys(safe(x.get_text(' ',strip=True)) for x in soup.select('main button,main span,main div,main p,main a')
                  if len(x.get_text(strip=True))<60 and any(s in x.get_text(' ',strip=True).lower() for s in (
                  'налич','корзин','под заказ','уточн','нет на','купить','ожидается','доступн','складе'))))
        record=[shop,url,state,row['price'],r.status_code,heading,json.dumps(fields,ensure_ascii=False),json.dumps(labels[:16],ensure_ascii=False)]
        rows.append(record)
        with gzip.open(path,'wt') as f:json.dump(record,f)
        print(record[2:],flush=True)
        if r.status_code != 200:break
        time.sleep(2)
write('feed-stock.csv','shop url stock price status heading facts labels',rows)
