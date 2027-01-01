"""Lossless compact display of neighboring titles. Braces mark varying runs."""
from desk import panels, indices, os, sys
from itertools import groupby
import json

def show(key):
    items = panels()
    for p in indices(key):
        shop, _, queries, rows = items[p]
        print(f'#{p} {shop}', '|'.join(queries))
        start = 1
        for facts, group in groupby(rows,lambda row:row[1]):
            titles = [t.replace('\n','↵') for t,_,_ in group]
            if facts:
                print('@',facts)
            elif start > 1:
                print('@-')
            while titles:
                best = (0, 1, titles[0])
                for n in range(2,min(len(titles),20)+1):
                    prefix = os.path.commonprefix(titles[:n])
                    suffix = os.path.commonprefix([t[len(prefix):][::-1] for t in titles[:n]])[::-1]
                    saving = (len(prefix)+len(suffix)-2)*(n-1)
                    if saving>=8 and saving/n>best[0]:
                        parts = [t[len(prefix):len(t)-len(suffix)] for t in titles[:n]]
                        assert [prefix+t+suffix for t in parts] == titles[:n]
                        best = saving/n, n, prefix+'{'+ '|'.join(parts)+'}'+suffix
                _,n,text = best
                print(str(start)+(f'-{start+n-1}' if n>1 else ''),text)
                start += n
                titles = titles[n:]

if __name__ == '__main__':
    show(sys.argv[1])
