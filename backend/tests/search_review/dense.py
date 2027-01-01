"""Lossless compact display of repeated titles, preserving all contexts and row numbers."""
from itertools import groupby
from desk import panels,indices,sys,os

def show(spec):
    data=panels()
    for i in indices(spec):
        s,_,queries,rows=data[i]
        print(i,s,'|'.join(queries))
        idx=1
        series=[]
        for title,sub in groupby(rows,lambda r:r[0]):
            info=tuple(t[1] for t in sub)
            series.append((idx,title,info))
            idx+=len(info)
        for info,run in groupby(series,lambda r:r[2]):
            if any(info): print('@','/'.join(t or '-' for t in info))
            elif run: print('@-')
            run=list(run)
            while run:
                start=run[0][0]
                best=(0,1,run[0][1])
                for n in range(2,min(len(run),20)+1):
                    titles=[r[1] for r in run[:n]]
                    prefix=os.path.commonprefix(titles)
                    suffix=os.path.commonprefix([t[len(prefix):][::-1] for t in titles])[::-1]
                    gain=(len(prefix)+len(suffix)-2)*(n-1)/n
                    if gain>best[0]:
                        parts=[t[len(prefix):len(t)-len(suffix)] for t in titles]
                        assert [prefix+t+suffix for t in parts]==titles
                        best=gain,n,prefix+'{'+'|'.join(parts)+'}'+suffix
                _,n,text=best
                stop=start+n*len(info)-1
                print(str(start)+('-'+str(stop) if stop>start else ''),text.replace('\n','↵'))
                run=run[n:]

if __name__=='__main__':
    show(sys.argv[1])
