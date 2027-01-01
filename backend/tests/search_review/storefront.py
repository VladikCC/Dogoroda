"""Independent observation of product pages, with a resumable two-page budget per shop.

Read vendor headings, price and availability metadata without importing the shop's parser.
Never persist response headers, session URLs, reviews or contact details.
"""
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, InvalidOperation
import gzip
import json
import re
import time
from urllib.parse import urljoin, urlsplit
from bs4 import BeautifulSoup
import requests
from corpus import RAW, OUT, read, write
from parsers.core import HEADERS

folder = RAW/'net/storefront'
folder.mkdir(exist_ok=True)


def safe(value):
    return re.sub(r'\+?375(?:[\s()-]*\d){9}|\S+@\S+|https?://\S+', '[removed]',
                  ' '.join(str(value).split()))[:250]


def inspect(content):
    soup = BeautifulSoup(content, 'lxml')
    h = soup.select_one('h1') or soup.title
    fields = defaultdict(list)

    def put(k, val):
        if isinstance(val, (str, int, float)) and val and safe(val) not in fields[k]:
            fields[k].append(safe(val))

    def visit(obj):
        if isinstance(obj, list):
            for x in obj:
                visit(x)
        if isinstance(obj, dict):
            if obj.get('@type') in ('Product', 'ProductGroup', 'Offer', 'AggregateOffer'):
                for k in ('name','price','lowPrice','highPrice','availability','priceCurrency','sku'):
                    v = obj.get(k)
                    if k == 'availability' and isinstance(v,str):
                        v = v.split('/')[-1]
                    put(k,v)
            for k in ('offers','@graph','mainEntity'):
                visit(obj.get(k))

    for tag in soup.select('script[type="application/ld+json"]'):
        try:
            visit(json.loads(tag.get_text()))
        except (ValueError,RecursionError):
            continue
    for node in soup.select('[itemprop="price"], [itemprop="availability"], meta[property$="price:amount"]'):
        k = node.get('itemprop','price')
        v = node.get('content') or node.get('href') or node.get_text(' ',strip=True)
        if k == 'availability':
            v = v.split('/')[-1]
        put(k,v)
    return safe(h.get_text(' ',strip=True)) if h else '', fields


def acquire(url):
    original = urlsplit(url)
    status, path = [], ''
    try:
        for i in range(3):
            u = urlsplit(url)
            if (not u.hostname or not u.hostname.endswith(('.by','.бел')) or u.scheme not in ('http','https')
                    or u.hostname.removeprefix('www.') != original.hostname.removeprefix('www.')
                    or u.username or u.password or u.port or u.query or not u.path.strip('/')):
                return status, path, '', {}, 'outside_product_path'
            r = requests.get(url, headers=HEADERS, timeout=(5,10), allow_redirects=False)
            status.append(r.status_code)
            path = u.path
            if r.is_redirect:
                url = urljoin(url, r.headers['location'])
                continue
            r.raise_for_status()
            if 'html' not in r.headers.get('Content-Type',''):
                return status,path,'',{},'non_html'
            h, fields = inspect(r.content)
            return status,path,h,fields,''
        return status,path,'',{},'redirect_limit'
    except requests.RequestException as exc:
        return status,path,'',{},type(exc).__name__


def numeric(value):
    try:
        return Decimal(re.sub(r'[^0-9.,]','',str(value)).replace(',','.'))
    except InvalidOperation:
        return None


def audit(pair):
    store, sources = pair
    rows, seen = [], set()
    for q, items in sources:
        if len(rows) == 2:
            break
        for pid,t,p,url,*_ in items:
            if url in seen or not urlsplit(url).path.strip('/'):
                continue
            seen.add(url)
            dest = folder/f'{store}-{len(rows)}.json.gz'
            if dest.exists():
                data = json.load(gzip.open(dest))
                assert data[:3] == [store,q,url]
            else:
                if store in blocked:
                    break
                data = [store,q,url,*acquire(url)]
                with gzip.open(dest.with_suffix('.tmp'),'wt') as f:
                    json.dump(data,f,ensure_ascii=False)
                dest.with_suffix('.tmp').replace(dest)
                time.sleep(2)
            _,_,_,status,path,heading,fields,error = data
            prices = fields.get('price',[])+fields.get('lowPrice',[])
            outcome = error or ('no_metadata' if not prices else
                                'seen' if numeric(p) in map(numeric,prices) else 'different')
            rows.append([store,q,pid,t,p,url,str(status),path,heading,json.dumps(fields,ensure_ascii=False),outcome])
            if 429 in status or 403 in status:
                return rows
            break
    return rows or [[store,'','','','','','','','','','rate_limit' if store in blocked else 'no_link']]


if __name__ == '__main__':
    plan = defaultdict(list)
    blocked = {s for s,q,e,*rest in read('expanded',OUT) if e and '429' in rest[-1]}
    for run in ['collection','expanded']:
        for f in sorted((RAW/'net'/run).glob('*.json.gz')):
            d = json.load(gzip.open(f))
            plan[d['shop']].append((d['q'],d['rows']))
    assert len(plan)==234
    with ThreadPoolExecutor(8) as pool:
        records = [row for rows in pool.map(audit,sorted(plan.items())) for row in rows]
    print(len(records),Counter(row[-1] for row in records))
    write('storefront.csv','shop query db_id title price url http final_path heading metadata price_check',records)
