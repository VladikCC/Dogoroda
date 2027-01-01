"""One real storefront per scenario. Reuse earlier single-store browser results when possible."""
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import json
import os
import time
import traceback
from browser import scenario, sync_playwright
from corpus import RAW, OUT, read, write

os.environ['REVIEW_CAPTURE']='whole-site'
folder=RAW/'net/site-summary'
folder.mkdir(exist_ok=True)
plan=defaultdict(list)
for s,q,error,checks,_,n,*_ in read("live",OUT):
    plan[s].append((bool(error),not int(n),abs(int(n)-6),q))
plan['kufar']=[(False,False,0,'iphone 15')]
assert len(plan)==235
earlier={}
for run in ('revision','pages','stock','followup'):
    path=OUT/f'browser-{run}.jsonl'
    for line in path.read_text().splitlines():
        if not line.endswith('}'):
            continue
        r=json.loads(line)
        if len(r['shops'])==1 and r['api'] and r['equal'] and not r['errors']:
            earlier[r['shops'][0]]=run,r


def batch(shops):
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        for i,s in enumerate(shops):
            if s in earlier or (folder/f'{s}.json').exists():
                continue
            q=min(plan[s])[-1]
            if s=='ergonomic':q='Bubago'
            if s=='audiohifi':q='JBL'
            w=1366 if i%2 else 390
            start=time.monotonic()
            try:
                r=scenario(browser,w,[s],q)
            except Exception as exc:
                r=dict(query=q,shops=[s],width=w,error=type(exc).__name__,
                       line=[e.lineno for e in traceback.extract_tb(exc.__traceback__) if e.filename.endswith('browser.py')])
                for ctx in list(browser.contexts):
                    ctx.close()
            r['seconds']=round(time.monotonic()-start,3)
            tmp=folder/f'{s}.tmp'
            tmp.write_text(json.dumps(r,ensure_ascii=False))
            tmp.replace(folder/f'{s}.json')
        browser.close()


def report():
    rows=[]
    for s in sorted(plan):
        if (path:=folder/f'{s}.json').exists():
            run,r='whole-site',json.loads(path.read_text())
        elif s in earlier:
            run,r=earlier[s]
        else:
            continue
        rows.append([s,run,r['query'],r['width'],r.get('api'),r.get('dom'),r.get('equal'),
                     len(r.get('sizes',[])),r.get('status'),r.get('inversions'),r.get('overflow'),
                     r.get('unresolved'),r.get('seconds'),r.get('error'),r.get('line')])
    write('site-coverage.csv','shop run query width api dom equal groups status inversions overflow unresolved elapsed browser_error line',rows)
    print(len(rows),sum(r[4] or 0 for r in rows),sum(r[4] is None for r in rows),flush=True)


if __name__=='__main__':
    shops=sorted(plan)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(batch,[shops[i::4] for i in range(4)]))
    report()
