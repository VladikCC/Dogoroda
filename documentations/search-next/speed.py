"""Interleave isolated workers, one at a time. The saved source tree is outside Git."""
import os, json, statistics, subprocess, sys
from pathlib import Path
from corpus import ROOT,RAW,write
dest=Path(__file__).parent
rows=[]
for i in range(1,6):
    for version in (['start','new'] if i%2 else ['new','start']):
        directory=ROOT if version=='new' else RAW/'next'
        env=dict(os.environ,PYTHONHASHSEED='0',PYTHONPATH=str(directory/'backend')+os.pathsep+os.environ['PYTHONPATH'])
        out=subprocess.check_output([sys.executable,'backend/tests/search_review/benchmark.py','new'],env=env)
        rows.append([i,version,*json.loads(out)])
        print(rows[-1],flush=True)
        write(sys.argv[1]+'.csv','trial version passed groups search grouping total',rows,dest)
for version in ('start','new'):
    print(version,[statistics.median(r[i] for r in rows if r[1]==version) for i in [4,5,6]])
