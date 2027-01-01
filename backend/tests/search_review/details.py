"""Look up only public product details needed for old index-to-detail discrepancies."""
import gzip
import json
from time import sleep
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
import requests
from corpus import RAW, OUT, read
from parsers.core import HEADERS, shop_url
from parsers.books_and_stationery.pars_penbox import product_offer as penbox
from parsers import SHOP_PARSERS

pool = __import__(SHOP_PARSERS['poolstore'].__module__,fromlist=['product_offer'])
sources = {
    '600': ('https://600.by/imsearch.php', 'search', '.imSearchPageResult h3 a[href]'),
    'penbox': ('https://penbox.by/rezultatyi-poiska/', 'search', '.sisea-result h3 a[href]'),
    'poolstore': ('https://pool-store.by/rezultatyi-poiska/', 'query', 'a.search-link[href]'),
}
wanted = {}
for n,q,s,t,_,ids,_,why,_ in read('trace', OUT):
    if s in sources and why != 'index_then_detail':
        wanted.setdefault((s,q), set()).add(t)
folder = RAW / 'net/details'
folder.mkdir(exist_ok=True)
cache = {}
for i, ((s,q),titles) in enumerate(wanted.items()):
    path = folder / f'{s}-{i}.json.gz'
    if path.exists() and not (s == '600' and q in ('Jura', 'DeLonghi') and '--refresh' in __import__('sys').argv):
        continue
    base,key,selector = sources[s]
    fields = {key:q}
    if s == 'penbox':
        fields['id'] = 8
    try:
        page = requests.get(base,params=fields,headers=HEADERS,timeout=10)
        page.raise_for_status()
        soup = BeautifulSoup(page.content,'lxml')
        records = []
        for a in soup.select(selector):
            title = a.get_text(' ',strip=True)
            if s == '600':
                title = title.partition(' - Ремонт')[0].partition('☎')[0].strip()
            link = shop_url(base, a['href'], product=True)
            if title not in titles or not link or urlsplit(link).hostname != urlsplit(base).hostname:
                continue
            if link not in cache:
                sleep(.8)
                if s == '600':
                    r = requests.get(link,headers=HEADERS,timeout=8)
                    r.raise_for_status()
                    body = BeautifulSoup(r.content,'lxml')
                    values = []
                    for card in body.select('.imProductListCard'):
                        anchor = card.select_one('.imProductListName a')
                        if anchor and shop_url(r.url,anchor.get('href','')) == r.url:
                            price = card.select_one('.imProductListPrice')
                            values.append([anchor.get_text(' ',strip=True),price.get_text(' ',strip=True) if price else ''])
                    cache[link] = values
                else:
                    offer = (penbox if s == 'penbox' else pool.product_offer)(link)
                    cache[link] = [[offer.title,str(offer.price)]] if offer else []
            records.append([title,cache[link]])
        with gzip.open(path,'wt') as f:
            json.dump([s,q,records],f,ensure_ascii=False)
        print(s,q,len(records),len(titles),flush=True)
    except requests.RequestException as error:
        print(s,type(error).__name__)
    sleep(1)
