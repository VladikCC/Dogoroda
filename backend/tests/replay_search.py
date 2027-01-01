"""Offline behavior comparison. Run with PYTHONPATH=backend, no DB or network needed."""
import argparse
import gzip
import json
from pathlib import Path

from grouping.best_offer import featured_groups
from grouping.models import OfferInput
from grouping.search import title_matches


DEFAULT = (Path(__file__).resolve().parents[2] / 'documentations' /
           'search-audit-2026-12-29' / 'snapshot.jsonl.gz')


def replay(path):
    queries = checks = cards = groups = changes = 0
    with gzip.open(path, 'rt', encoding='utf8') as stream:
        for line in stream:
            case = json.loads(line)
            query = case['q']
            queries += 1
            for shop, title, category, extra, saved in case['checks']:
                checks += 1
                current = title_matches(query, title, category=category, extra=extra)
                if current != saved:
                    changes += 1
                    print(query, shop, title, saved, '->', current, sep='\t')
            # Keep the second stage's input fixed even if the filter changed.
            offers = [OfferInput(**row) for row in case['offers']]
            cards += len(offers)
            for batch in (offers, offers[::-1]):
                result = featured_groups(query, batch)
                actual = [[g.best_offer_id, *g.other_offer_ids] for g in result if g.offers_count > 1]
                if actual != case['groups']:
                    changes += 1
                    print(query, 'groups', case['groups'], '->', actual, sep='\t')
                    break
            groups += len(case['groups'])
    print(f'{queries=} {checks=} {cards=} {groups=} {changes=}')
    return 1 if changes or not queries else 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', nargs='?', type=Path, default=DEFAULT)
    raise SystemExit(replay(parser.parse_args().snapshot))
