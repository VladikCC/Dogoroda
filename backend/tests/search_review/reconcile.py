"""Pair old excess calls with fresh observations. No inference of historical network data."""
from collections import Counter
import gzip
import json
import re
from corpus import RAW, OUT, read, snap, write


def status(raw, value, text=''):
    if value:
        return 'now_priced'
    if re.search('нет в наличии|нет на складе|товар закончился|снят с производства',text,re.I):
        return 'unavailable'
    if re.search(r'только в составе',text,re.I):
        return 'kit_only'
    if re.fullmatch(r'0+(?:[.,]0+)?\s*(?:BYN|руб\.?|р\.?)?',raw,re.I):
        return 'zero'
    if re.search('под заказ',raw,re.I):
        return 'price_on_order'
    if re.search('за секцию',raw,re.I):
        return 'price_per_section'
    if re.search('уточн|не указана|узнать цену|по запросу',raw+' '+text,re.I):
        return 'inquiry'
    if not raw or raw in ('—','None'):
        return 'no_price_element_or_empty'
    return 'unknown_format'


def main():
    old = dict(snap())
    fresh, html, feed, details, retry = {}, {}, {}, {}, {}
    net = RAW/'net'
    for f in (net/'collection').glob('*.gz'):
        d = json.load(gzip.open(f))
        s,q = d['shop'],d['q']
        fresh[s,q] = d
        for i,raw,value,text in d['prices']:
            t = d['checks'][i-1][0]
            raw = ' | '.join(raw)
            html[s,q,t] = status(raw,value,text),raw
    for f in (net/'feeds').glob('*.gz'):
        s,q,rows,saved = json.load(gzip.open(f))
        for t,raw,value,url,dup in rows:
            reason = 'invalid_url' if not url else 'repeated_url' if dup else status(raw,value)
            feed[s,q,t] = reason,raw
    for f in (net/'details').glob('*.gz'):
        s,q,rows = json.load(gzip.open(f))
        for t,values in rows:
            details[s,q,t] = values
    # Match the exact observed title, including when a narrower query was needed.
    listings = {}
    for shop in ('bymed', 'office', 'timy'):
        for index in range(3 if shop == 'bymed' else 2):
            suffix = '-checked' if shop == 'bymed' else ''
            path = net/'listings'/f'{shop}-{index}{suffix}.json.gz'
            if not path.exists():
                continue
            data = json.load(gzip.open(path))
            for title, path, prices, text in data['cards']:
                raw = next((p for p in prices if p), '')
                key = (shop, ' '.join(title.split()))
                reason = status(raw, None, text)
                if not raw and 'Уточнить наличие' in text:
                    reason = 'stock_inquiry'
                listings.setdefault(key, {})[data['query']] = (reason, path, prices)
    # Decisions after reading detail-status.csv and detail-gaps.csv. These
    # page classifications refer exclusively to the recorded public URLs.
    decisions = [
        'service','category','detail_zero','service','category',
        'unavailable','unavailable','unavailable','unavailable','unavailable',
        'category','category','category','category','unavailable',
        'inquiry','inquiry','category',
    ]
    detail_observations = {}
    if (OUT/'detail-status.csv').exists():
        for (shop,title,url,_),decision in zip(read('detail-status',OUT),decisions,strict=True):
            detail_observations[shop,title] = decision,url
    trials = []
    for prefix in ['retry','rolling']:
        for f in sorted(net.glob(prefix+'-*.json.gz')):
            _,s,q = f.name.removesuffix('.json.gz').split('-',2)
            records = json.load(gzip.open(f))
            retry[s,q.casefold()] = {t for t,*_ in records}
            orig = next((len(v['rows']) for (store,name),v in fresh.items()
                         if s==store and name.casefold()==q.casefold()),None)
            trials.append([prefix,s,q,orig,len(records),sum((facts or {}).get('price_kind')=='on_order'
                                                             for t,p,facts in records)])
    write('retries.csv','run shop query initial saved on_order', trials)
    out = []
    for n,q,s,t,seq,ids,saved,stage,_ in read('trace', OUT):
        key = s,q,t
        doc = old[int(n)]
        evidence = ''
        if stage == 'index_then_detail':
            result = 'recheck'
            evidence = saved
        elif s == 'toolsbox':
            matches = [o['id'] for o in doc['offers'] if o['shop']==s and
                       re.sub(r'\s+','',o['title']) == re.sub(r'\s+','',t)]
            assert len(matches)==1
            result = 'recheck_spacing'
            evidence = matches[0]
        elif s == 'life':
            result = 'after_index_limit'
            evidence = [title for shop,title,*_,passed in doc['checks'] if shop == s and passed].index(t) + 1
        elif s == '1k':
            result = 'missing_price_on_retry'
        elif key in html:
            result,evidence = html[key]
        elif key in feed:
            result,evidence = feed[key]
        elif key in details:
            values = details[key]
            if not values:
                result,evidence = detail_observations.get((s,t),('no_detail_offer',''))
                if s == 'poolstore' and seq=='1' and len(ids.split(','))==2:
                    result='recheck_before_price'
            elif s == 'poolstore' and seq=='1':
                result = 'recheck_before_price'
            else:
                found = [o['id'] for o in doc['offers'] if o['shop']==s and o['title']==values[0][0]]
                result = 'index_relabelled' if found else 'detail_' + status(values[0][1],None)
                evidence = json.dumps([values,found],ensure_ascii=False)
        elif (candidates := listings.get((s, ' '.join(t.split())))):
            lookup = q if q in candidates else next(iter(candidates))
            result, path, prices = candidates[lookup]
            evidence = json.dumps([lookup, path, prices], ensure_ascii=False)
        else:
            result = 'not_observed_again'
        new = retry.get((s, q.casefold()))
        out.append([n,q,s,t,seq,ids,stage,result,evidence, t in new if new is not None else ''])
    assert len(out)==938
    write('reconciliation.csv','q_id query shop title excess check_ids historical_stage observation evidence saved_on_retry',out)
    print(Counter(r[7] for r in out))
    print(Counter((r[2],r[7]) for r in out if r[7] in ('unknown_format','not_observed_again','detail_unknown_format','no_detail_offer')))


if __name__ == '__main__':
    main()
