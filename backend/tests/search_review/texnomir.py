"""Cross-check public autocomplete with the shop's regular search page."""
from collections import Counter
import gzip
import json
import time
from urllib.parse import urlsplit
import requests
from bs4 import BeautifulSoup
from corpus import RAW, write
from parsers.core import HEADERS
from storefront import safe

base = 'https://texnomir.by'
folder = RAW/'net/texnomir'
folder.mkdir(exist_ok=True)


def fetch(q):
    response = requests.post(base+'/search',data={'term':q},headers=HEADERS,timeout=12)
    response.raise_for_status()
    rows = [{k:r.get(k) for k in ('id','title','price','productUrl','thumbnailUrl','stock')} for r in response.json()]
    time.sleep(2)
    listing = requests.get(base+'/search',params={'term':q},headers=HEADERS,timeout=12)
    listing.raise_for_status()
    soup = BeautifulSoup(listing.content,'lxml')
    anchors = {urlsplit(a['href']).path:safe(a.get_text(' ',strip=True)) for a in soup.select('main a[href]')}
    cards = [[c.get('data-product-id'),safe(c.get_text(' ',strip=True))] for c in soup.select('main .product-card')]
    return dict(query=q,rows=rows,anchors=anchors,cards=cards,
                pagers=[urlsplit(a['href']).path for a in soup.select('main a[href*="page="]')])


if __name__ == '__main__':
    out = []
    for i,query in enumerate(['Samsung','Apple iPhone 13','наушники','Canon EOS','отпйчукдш']):
        path = folder/f'{i}.json.gz'
        if not path.exists():
            data = fetch(query)
            with gzip.open(path,'wt') as f:
                json.dump(data,f,ensure_ascii=False)
            time.sleep(2)
        data = json.load(gzip.open(path))
        assert query == data['query']
        rows = data['rows']
        paths = {urlsplit(x['productUrl']).path for x in rows}
        out.append([query,len(rows),len(paths),len(data['cards']),len(paths & data['anchors'].keys()),
                    len(data['pagers']),str(Counter(r['stock'] for r in rows))])
        print(out[-1],flush=True)
    write('texnomir-detail.csv','query json unique html linked pages stock',out)
