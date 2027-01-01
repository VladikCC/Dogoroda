"""Reconcile positive checks to saved offers, retaining uncertain causes explicitly."""
from collections import Counter
from corpus import OUT, RAW, read, snap, write

DETAIL = {'600', 'medtehnika', 'toolsbox', 'life', 'penbox', 'poolstore'}


def main():
    data = dict(snap())
    out = []
    for qid, query, shop, title, passed, saved, diff, checks, offers in read('delta', OUT):
        doc = data[int(qid)]
        ids = list(map(int, checks.split(',')))
        src, = (RAW / 'base/backend/parsers').glob(f'*/pars_{shop}.py')
        code = src.read_text()
        positive = [(i, t) for i, (s, t, _, _, ok) in enumerate(doc['checks'], 1) if s == shop and ok]
        cards = [o['title'] for o in doc['offers'] if o['shop'] == shop]
        assert [i for i, t in positive if t == title] == ids
        assert len(ids) == int(passed) == int(saved) + int(diff)
        for pos, ref in enumerate(ids[:int(diff)]):
            reason = ''
            if shop == 'life':
                names = [t for _, t in positive]
                assert names[-len(cards):] == cards == names[:len(cards)]
                assert len(set(names[:-len(cards)])) == len(names)-len(cards)
                if saved == '1':
                    reason = 'index_then_detail'
                else:
                    assert len(cards) == 12 and names.index(title) >= 12
                    reason = 'after_12_or_reused_url'
            elif shop in DETAIL:
                if saved == '1':
                    reason = 'index_then_detail'
                elif shop == '600':
                    reason = 'index_title_differs_or_detail_unavailable'
                else:
                    reason = 'detail_missing_changed_or_rejected'
            elif 'parse_html_shop' in code or 'html_fragment' in code:
                reason = 'no_parseable_positive_price'
            elif 'parse_offer_feed' in code or 'save_offers' in code:
                reason = 'price_or_url_or_duplicate'
            elif shop == '1k':
                reason = 'missing_or_zero_price_or_link'
            assert reason, shop
            out.append((qid, query, shop, title, pos+1, checks, offers, reason, str(src.relative_to(RAW / 'base'))))
    assert len(out) == 938
    write('trace.csv', 'q_id query shop title excess_number check_ids offer_ids stage parser', out)
    print(Counter(r[-2] for r in out))


if __name__ == '__main__':
    main()
