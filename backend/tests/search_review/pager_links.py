"""Reproduce apparently ignored next-page links. Keep only listing and navigation data."""
from listings import HEADERS, RAW, OUT, SHOP_PARSERS, BeautifulSoup, safe
from corpus import read, write
from urllib.parse import urlsplit, parse_qsl
from concurrent.futures import ThreadPoolExecutor
import requests, re, time, gzip, json

folder = RAW/'net/pager_links'
folder.mkdir(exist_ok=True)


def check(row):
    s,q,prior,*_=row
    cfg=SHOP_PARSERS[s].args[1]
    fields={**dict(cfg.params),cfg.query_param:q}
    path=folder/f'{s}.json.gz'
    if path.exists():
        return json.load(gzip.open(path))['summary']
    data=[]
    for i in [1,2]:
        try:
            r=requests.get(cfg.url,params=fields,headers=HEADERS,timeout=12)
            r.raise_for_status()
        except requests.RequestException:
            break
        soup=BeautifulSoup(r.content,'lxml')
        links=[]
        for a in soup.select('a[href]'):
            if not re.search(r'[?&](?:p|page|PAGEN_\d+)=2(?:&|$)',a['href']):
                continue
            lim=urlsplit(a['href'])
            args=dict(parse_qsl(lim.query,keep_blank_values=True))
            for k,v in args.items():
                if v=='2' and re.fullmatch(r'p|page|PAGEN_\d+',k):
                    fields[k]=2
            links.append([lim.path,{k:v if k in fields or k=='sort_type' else '' for k,v in args.items()},
                          a.get('class',[]),safe(a.get_text(' ',strip=True))])
        cards=[]
        for c in soup.select(cfg.cards):
            a=c.select_one(cfg.title_link)
            if a:
                cards.append([urlsplit(a.get('href','')).path,safe(a.get_text(' ',strip=True)),safe(c.get_text(' ',strip=True))])
        data.append([urlsplit(r.url).path,links,cards])
        if i==1:
            time.sleep(2)
    urls=[set(x[0] for x in d[2]) for d in data]
    summary=[s,q,prior,len(urls[0]) if urls else '',len(urls[1]-urls[0]) if len(urls)>1 else '',
             json.dumps(data[0][1][:1],ensure_ascii=False) if urls else '']
    with gzip.open(path,'wt') as f:
        json.dump(dict(summary=summary,data=data),f,ensure_ascii=False)
    return summary


if __name__=='__main__':
    plan={r[0]:r for r in read('pages',OUT) if r[3]=='1' and r[0]!='chitatel'}
    with ThreadPoolExecutor(4) as pool:
        out=list(pool.map(check,plan.values()))
    write('pager-links.csv','shop query prior first additional link',out)
    for r in out:print(*r)
