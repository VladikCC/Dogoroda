"""Find review candidates across every offer, without importing production grouping code."""
from collections import defaultdict, Counter
import json
import re
import unicodedata

import numpy as np
from rapidfuzz import fuzz, process

from corpus import OUT, read, snap, write


def signature(t):
    # Retrieval only. Preserve original spellings and facts for review.
    t = unicodedata.normalize("NFC", t).casefold().replace("ё","е")
    t = re.sub(r'(\d)\s*(гб|gb|гбайт)\b',r'\1gb',t)
    t = re.sub(r'(\d)\s*(тб|tb)\b',r'\1tb',t)
    t = re.sub(r'(\d+)(?:gb)?\s*/\s*(\d+)(gb|tb)',r'\1gb \2\3',t)
    t = re.sub(r'(?<=\d)\s*[xх×*]\s*(?=\d)','x',t)
    words = re.findall(r'\w+|\+',t)
    synonyms = dict(белый='white',черный='black',серебристый='silver',розовый='pink',серый='gray',
                    оранжевый='orange',бежевый='beige',синий='blue',красный='red',зеленый='green',
                    айфон='iphone',самсунг='samsung',голубой='lightblue',беспроводные='wireless')
    words = {synonyms.get(w,w) for w in words} - {'мобильный','телефон','смартфон','smartphone'}
    return ' '.join(sorted(words))


def review():
    prior = defaultdict(list)
    for n,q,ids,*_ in read('semantic/candidates'):
        prior[int(n)].append(frozenset(json.loads(ids)))
    rows,proposals = [],[]
    totals=Counter()
    for n,d in snap():
        offers = d['offers']
        if not offers:
            continue
        totals['pairs'] += len(offers)*(len(offers)-1)//2
        keys = [signature(o['title']) for o in offers]
        scores = process.cdist(keys,keys,scorer=fuzz.ratio,dtype=np.float32)
        np.fill_diagonal(scores,-1)
        near = defaultdict(list)
        for k,r in enumerate(offers):
            near[keys[k]].append(r)
            matches = np.argsort(-scores[k],kind='stable')[:min(4,len(offers)-1)]
            rows.append([n,r['id'],r['title'],json.dumps(r['facts'],ensure_ascii=False),
                         ','.join(str(offers[j]['id']) for j in matches),
                         ','.join(f'{scores[k,j]:.2f}' for j in matches),
                         sum(r['id'] in ids for ids in prior[n])])
        for group in near.values():
            ids = frozenset(o['id'] for o in group)
            if len(ids)<3 or any(ids<=g for g in prior[n]):
                continue
            proposals.append([n,d['q'],json.dumps(sorted(ids)),len(group),
                              json.dumps(list(dict.fromkeys(r['title'] for r in group)),ensure_ascii=False),
                              json.dumps([r['facts'] for r in group],ensure_ascii=False)])
    assert len(rows)==18658
    write('neighbors.csv.gz','q_id id title facts closest_ids scores prior_sets',rows)
    write('proposals.csv','q_id query ids size titles facts',proposals)
    print(totals, len(rows),len(proposals),sum(r[3] for r in proposals))


if __name__ == '__main__':
    review()
