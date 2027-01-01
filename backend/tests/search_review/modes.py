"""Evaluate the frozen holdout and snapshot across exact and fuzzy settings."""
import csv
import gzip
import hashlib
import json
from collections import Counter
import sys
import time
from corpus import OUT, RAW, snap, write
from grouping.search import title_matches

MODES = ['exact',0,1,5,10,15,25,50,99,100]
SHA = 'd6179f065dc1ab376f2a982fc538684e89e8315f2c3966161e6aed24b877b6d6'


def control():
    data = OUT / 'holdout.tsv'
    assert hashlib.sha256(data.read_bytes()).hexdigest()==SHA
    with data.open() as f:
        for i,(query,yes,no,intent) in enumerate(list(csv.reader(f,delimiter='\t'))[1:],1):
            yield i,query,yes,True,intent
            yield i,query,no,False,intent


def run(tag):
    batch=list(control())
    assert len(batch)==160
    qs=list(snap())
    measurements=[]
    for mode in MODES:
        def test(q,t,c='',e=()):
            return title_matches(q,t,mode!='exact',mode if mode!='exact' else 0,category=c,extra=e)
        start=time.perf_counter()
        flags=[''.join('1' if test(d['q'],t,c,e) else '0' for _,t,c,e,_ in d['checks']) for n,d in qs]
        elapsed=time.perf_counter()-start
        result=[test(q,t) for i,q,t,y,reason in batch]
        measurements.append((mode,flags,elapsed,result))
    (RAW/'work'/f'modes-{tag}.json').write_text(json.dumps(measurements))


def report():
    left,right=[json.loads((RAW/'work'/f'modes-{tag}.json').read_text()) for tag in ('base','new')]
    with gzip.open(OUT/'reviewed.csv.gz','rt',encoding='utf-8-sig') as f:
        labels={(int(r['q_id']),int(r['signed_id'])):r['show']=='True' for r in csv.DictReader(f,delimiter=';')
                if r['show'] and int(r['signed_id'])>0}
    summary,details=[],[]
    def score(y,p):
        return ('T' if y==p else 'F')+('P' if p else 'N')
    for a,b in zip(left,right,strict=True):
        assert a[0]==b[0]
        for (i,q,t,expected,intent),x,y in zip(control(),a[-1],b[-1],strict=True):
            details.append([a[0],i,q,t,expected,intent,x,y])
        for version,(mode,flags,elapsed,actual) in [('base',a),('new',b)]:
            test=Counter(score(row[3],result) for row,result in zip(control(),actual,strict=True))
            saved=Counter(score(expected,flags[n-1][i-1]=='1') for (n,i),expected in labels.items())
            for name,counts,passed,sec in [('control',test,sum(actual),''),('snapshot',saved,sum(f.count('1') for f in flags),round(elapsed,4))]:
                tp=counts['TP']
                summary.append([mode,version,name,counts.total(),passed,*[counts[k] for k in ['TP','FP','TN','FN']],
                                round(tp/(tp+counts['FP']),6) if tp+counts['FP'] else '',
                                round(tp/(tp+counts['FN']),6) if tp+counts['FN'] else '',sec])
    write('modes.csv','mode version dataset evaluated total_pass TP FP TN FN precision recall seconds',summary)
    write('control-results.csv','mode id query title expected intent before after',details)
    print([r for r in summary if r[0]==10])


if __name__=='__main__':
    report() if sys.argv[1]=='report' else run(sys.argv[1])
