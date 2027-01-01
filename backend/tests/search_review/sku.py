"""Independent retrieval of triples by shared catalogue fragments."""
from corpus import Counter, defaultdict, json, re, snap, read, OUT, write
pool=defaultdict(list)
for s,n,q,t,ids,*r in read('identity',OUT):
 pool[int(n)].append(set(json.loads(ids)))
for n,q,ids,*r in read('proposals',OUT):
 pool[int(n)].append(set(json.loads(ids)))
candidates=[]
for n,d in snap():
 groups=defaultdict(list)
 for r in d['offers']:
  t=r['title'].casefold().replace('ё','е')
  for a in dict.fromkeys(re.findall(r'(?<!\w)[a-z0-9][-a-z0-9./]{4,}(?!\w)',t)):
   k=re.sub(r'[^a-z0-9]','',a)
   if len(k)>=5 and re.search(r'\d',k) and not re.fullmatch(r'\d+(?:gb|tb|mah|ml|mm|w|hz|inch)',k):
    groups[k].append(r)
 seen=set()
 for k,ls in sorted(groups.items(),key=lambda x:-len(x[0])):
  ids=frozenset(r['id'] for r in ls)
  if len(ids)<3 or ids in seen or any(ids<=g for g in pool[n]):continue
  seen.add(ids)
  candidates.append([n,d['q'],k,sorted(ids),list(dict.fromkeys(r['title'] for r in ls))])
def view(start,stop):
 data=dict(snap())
 seen={}
 for i,(n,q,k,ids,ts) in enumerate(candidates,1):
  if i>stop:break
  members=[r for r in data[n]['offers'] if r['id'] in ids]
  sig=Counter((r['title'],json.dumps(r['facts'] or {},sort_keys=True,ensure_ascii=False,separators=(',',':'))) for r in members)
  key=tuple(sorted(sig))
  if i>=start:
   if key in seen:print(i,'=',seen[key]);continue
   print(i,k,'|'.join(str(cnt)+'*'+re.sub(re.escape(k),'#',t,flags=re.I)+(f if f!='{}' else '') for (t,f),cnt in sig.items()))
  seen.setdefault(key,i)

if __name__=='__main__':
 import sys
 view(*map(int,sys.argv[1:]))
