"""One filter + one grouping call per query. Compare with isolated Python processes."""
import json
import os
import statistics
import subprocess
import sys
import time
from corpus import RAW, snap, write


def measure(version):
    from grouping.best_offer import featured_groups
    from grouping.models import OfferInput
    from grouping.search import title_matches
    options = {} if version == 'base' else {'strict_variants': True}
    inputs = [(d['q'], d['checks'], [OfferInput(**o) for o in d['offers']]) for n,d in snap()]
    search = group = passed = collapsed = 0
    for q,checks,offers in inputs:
        start = time.perf_counter()
        passed += sum(title_matches(q,t,category=c,extra=e) for _,t,c,e,_ in checks)
        split = time.perf_counter()
        collapsed += sum(x.offers_count>1 for x in featured_groups(q,offers,**options))
        search += split-start
        group += time.perf_counter()-split
    print(json.dumps([passed,collapsed,round(search,4),round(group,4),round(search+group,4)]))


def run():
    data = []
    for trial in range(1,6):
        for version in (['base','new'] if trial%2 else ['new','base']):
            env = dict(os.environ,PYTHONHASHSEED='0')
            if version == 'base':
                env['PYTHONPATH'] = str(RAW/'base/backend') + os.pathsep + env['PYTHONPATH']
            output = subprocess.check_output([sys.executable,__file__,version],env=env)
            data.append([trial,version,*json.loads(output)])
            print(data[-1],flush=True)
    write('performance.csv','trial version passed groups search_seconds group_seconds total_seconds',data)
    for version in ['base','new']:
        print(version,[statistics.median(r[i] for r in data if r[1]==version) for i in [4,5,6]])


if __name__ == '__main__':
    run() if len(sys.argv)==1 else measure(sys.argv[1])
