"""Revisit only listings with ambiguous availability on priced items."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from importlib import import_module
import gzip
import json
import re
from bs4 import BeautifulSoup
import requests
from corpus import RAW, ROOT, OUT, read, write
from parsers.core import HEADERS, HtmlSearch

stock = re.compile(r'\b(?:нет в наличии|нет на складе|товар закончился|снят с производства|под заказ|предзаказ|в наличии|сообщить о поступлении|ожидается|наличие:\s*(?:много|мало))\b',re.I)
folder = RAW/'net/stock'
folder.mkdir(exist_ok=True)


def collect(shop):
    file = folder/f'{shop}.json.gz'
    if file.exists():
        return json.load(gzip.open(file))
    src, = (ROOT/'backend/parsers').glob(f'*/pars_{shop}.py')
    cfg = getattr(import_module('parsers.'+src.parent.name+'.'+src.stem),'SEARCH',None)
    if not isinstance(cfg,HtmlSearch) or shop in blocked:
        return []
    q = selected[shop][1]
    result = []
    try:
        fields = {**dict(cfg.params),cfg.query_param:q}
        if shop=='isu':
            r = requests.post(cfg.url,data={**fields,'type':'search'},headers=HEADERS,timeout=10)
        else:
            r = requests.request(cfg.method,cfg.url,headers=HEADERS,timeout=10,
                                 **({'params':fields} if cfg.method=='GET' else {'data':fields}))
        r.raise_for_status()
        soup=BeautifulSoup(r.json()['content'] if shop=='isu' else r.content,'lxml')
        for i,card in enumerate(soup.select(cfg.cards)):
            labels=[]
            for tag in card.find_all(string=stock):
                if tag.parent.name in {'script','style'}:
                    continue
                path=[]
                for x in tag.parents:
                    if x==card:
                        break
                    path.append('.'.join([x.name,*x.get('class',[])]))
                    if x.has_attr('hidden') or 'display:none' in x.get('style','').replace(' ',''):
                        path.append('hidden')
                        break
                labels.append([stock.search(tag)[0].lower(),' '.join(path)])
            result.append([shop,q,i,labels])
    except (ValueError,KeyError,requests.RequestException) as e:
        result.append([shop,q,-1,[[type(e).__name__,'']]])
    with gzip.open(file,'wt') as f:
        json.dump(result,f,ensure_ascii=False)
    return result


if __name__=='__main__':
    selected={}
    blocked={s for s,q,e,*rest in read('expanded',OUT) if e and '429' in rest[-1]}
    for run in ('collection','expanded'):
        for f in sorted((RAW/'net'/run).glob('*.json.gz')):
            d=json.load(gzip.open(f))
            s=d['shop']
            n=sum(bool(price and any(x.lower()!='в наличии' for x in stock.findall(text)))
                  for _,_,price,text in d['prices'])
            if n>selected.get(s,(0,''))[0]:
                selected[s]=(n,d['q'])
    with ThreadPoolExecutor(6) as pool:
        rows=[r for b in pool.map(collect,sorted(selected)) for r in b]
    write('stock.csv','shop query row evidence',rows)
    print(len(selected),len(rows))
    for (s,k,v),count in Counter((s,k,v) for s,q,i,labels in rows for k,v in labels if k!='в наличии').items():
        print(s,count,k,v[:85])
