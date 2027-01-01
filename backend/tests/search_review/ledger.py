"""Join explicit independent decisions to frozen inputs, then compare to replays."""
from collections import Counter
import json
from corpus import snap, read, write, RAW, OUT
from desk import CODES, SHOW, BEST, panels, judgments, expand, indices
from disputes import annotations, evidence


def proposals():
    reasons = {
        '1-5,8-9': 'У части экземпляров нет сведений о единице продажи. Состав полного набора не подтверждён.',
        '6-7': 'Нет полного регионального кода планшета.',
        '10-16': 'Не подтверждена одинаковая комплектация процессоров BOX или OEM.',
        '17-31,44-52': 'Не подтверждены региональная модификация и тип SIM. Отдельно проверять ОЗУ и цену от.',
        '32-39,43': 'Множество вариантов или стартовая цена. Обивка и отделка не идентифицированы.',
        '40-42,57-58': 'Нет ISBN или достаточных данных об издании и издательстве.',
        '53-56': 'Среди Sony есть карточки с несколькими вариантами. Одиночные исполнения сверяются отдельно.',
    }
    by_id = {i: why for spec, why in reasons.items() for i in indices(spec)}
    rows = [[i, n, q, ids, size, False, by_id[i]] for i, (n,q,ids,size,*_) in enumerate(read('proposals',OUT),1)]
    assert len(by_id) == len(rows) == 58
    write('proposal-review.csv', 'id q_id query members size merge_all reason', rows)


def decisions():
    items = panels()
    labels = {(n,i):(code,note) for n,i,p,j,code,note in expand(items, judgments(items))}
    cells = {(n,i):(p,j) for p,(_,qs,_,titles) in items.items() for j,(_,_,refs) in enumerate(titles,1)
             for n,ids in zip(qs,refs,strict=True) for i in ids}
    assert len(cells)==65904
    extra = annotations()
    unclear = []
    for k,n,q,s,title,ids,ctx,prior in evidence():
        for i in ids:
            if k in extra:
                assert (n,i) not in labels or labels[n,i][0]==extra[k][0], (k,n,i,labels.get((n,i)),extra[k])
                labels[n,i]=extra[k]
            code,note=labels[n,i]
            unclear.append([k,n,q,s,title,i,code,CODES[code],note])
    assert len(unclear)==820
    write('unclear-reviewed.csv','case q_id query shop title signed_id decision class reason',unclear)
    print('disputes',len(set(r[0] for r in unclear)), 'unknown',sorted(set(r[0] for r in unclear if r[6]=='?')))
    return cells,labels


def report():
    cells,labels=decisions()
    base,new,enriched=[json.loads((RAW/'work'/f'{tag}.json').read_text())[0] for tag in ('base','new','enriched')]
    from coverage import gold
    memberships,_=gold()
    expected={(n,i):json.dumps(sorted(ids)) for n,sets in memberships.items() for ids in sets for i in ids}
    totals=Counter()
    table,aggregate,groups=[],[],[]
    cols='pending_checks pending_cards unknown_checks unknown_cards reviewed_checks reviewed_cards TP0 FP0 TN0 FN0 TP FP TN FN'
    for (n,d),a,b,c in zip(snap(),base,new,enriched,strict=True):
        assert a[:2]==b[:2]==c[:2]==[n,d['q']]
        counts=Counter()
        groups.append([n,d['q'],json.dumps(c[3])])
        def record(i,s,t,ctx,initial='',price=''):
            code,note=labels.get((n,i),('',''))
            kind='checks' if i>0 else 'cards'
            counts[('pending_' if not code else 'unknown_' if code=='?' else 'reviewed_')+kind]+=1
            known=code not in ('','?')
            flags=[]
            for run,suffix in [(a,'0'),(b,'')]:
                if i>0:
                    actual=run[2][i-1]=='1'
                    flags.append(actual)
                    if known:
                        counts[('T' if actual==(code in SHOW) else 'F')+('P' if actual else 'N')+suffix]+=1
                else:
                    flags.append('')
            group=next((g for g in c[3] if -i in g),[]) if i<0 else []
            table.append([n,d['q'],i,s,t,json.dumps(ctx,ensure_ascii=False),price,*cells[n,i],code,
                          CODES.get(code,'ожидает оценки'),note,code in SHOW if known else '',
                          code in BEST if known else '',initial,*flags,
                          expected.get((n,-i),'') if i<0 else '',json.dumps(group) if group else ''])
        for i,(s,t,cat,ext,init) in enumerate(d['checks'],1):
            record(i,s,t,[cat,ext],init)
        for o in d['offers']:
            record(-o['id'],o['shop'],o['title'],o['facts'],price=o['price'])
        aggregate.append([n,d['q'],*[counts[k] for k in cols.split()]])
        totals.update(counts)
    assert len(table)==len(cells)
    write('reviewed.csv.gz','q_id query signed_id shop title context price panel row decision class reason show best_by_meaning initial before after validated_set featured_with_conditions',table)
    write('metrics.csv','q_id query '+cols,aggregate)
    write('conditions.csv','q_id query featured_with_conditions',groups)
    print(totals)
    print('groups with conditions',sum(len(g)>1 for n,q,_,gs in enriched for g in gs))


if __name__=='__main__':
    proposals()
    report()
