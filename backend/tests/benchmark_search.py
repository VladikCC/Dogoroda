"""Offline title-only comparison. Run with PYTHONPATH=backend, DATABASE_URL=sqlite://."""
import json
from pathlib import Path
import re
from unittest.mock import patch

from rapidfuzz import fuzz
from rapidfuzz.distance import DamerauLevenshtein, JaroWinkler, Levenshtein

from grouping.search import word_score
from parsers.matching import matches_search


def measure(rows, predict):
    tp = fp = fn = 0
    for q, title, expected, _ in rows:
        hit = predict(q, title)
        tp += hit and expected
        fp += hit and not expected
        fn += not hit and expected
    return tp, fp, fn, tp / max(1, tp + fp), tp / max(1, tp + fn), 2 * tp / max(1, 2 * tp + fp + fn)


def baseline(q, title, scorer, threshold):
    a, b = [re.sub(r'[^\w/ ]', '', s.casefold()).strip() for s in (q, title)]
    return a in b or scorer(a, b) >= threshold


def typo_cases(rows):
    # One change per query. Never change digits or model codes.
    for q, title, expected, shop in rows:
        for word in sorted(set(q.split())):
            if not word.isalpha() or len(word) < 5:
                continue
            mid = len(word) // 2
            for change in (word[:mid] + word[mid + 1:],
                           word[:mid] + word[mid:mid + 2][::-1] + word[mid + 2:]):
                if change != word:
                    yield q.replace(word, change), title, expected, shop


def compare_words(rows):
    print("Synthetic typos", len(rows), 'TP FP FN precision recall F1')
    for method in (fuzz.ratio, fuzz.partial_ratio, fuzz.WRatio, fuzz.token_set_ratio,
                   Levenshtein, DamerauLevenshtein, JaroWinkler, word_score):
        scorer = method if callable(method) else lambda a, b: method.normalized_similarity(a, b) * 100
        with patch('grouping.search.word_score', scorer):
            stats = measure(rows, matches_search)
        print('%-26s %4d %4d %4d %.3f %.3f %.3f' % (method.__name__.split('.')[-1], *stats))


if __name__ == '__main__':
    combined = []
    for dataset in sorted((Path(__file__).parent / 'fixtures/search').glob('*.json')):
        rows = json.loads(dataset.read_text(encoding='utf-8'))
        combined.extend(rows)
        print(dataset.name, len(rows), 'TP FP FN precision recall F1')
        for scorer in (fuzz.ratio, fuzz.partial_ratio, fuzz.token_sort_ratio, fuzz.token_set_ratio,
                       fuzz.partial_token_set_ratio, fuzz.token_ratio, fuzz.WRatio, fuzz.QRatio):
            stats = measure(rows, lambda q, t: baseline(q, t, scorer, 90))
            print('%-26s %4d %4d %4d %.3f %.3f %.3f' % (scorer.__name__, *stats))
        for level in (80, 85, 90, 95, 100):
            stats = measure(rows, lambda q, t: matches_search(q, t, True, 100 - level))
            print('%-26s %4d %4d %4d %.3f %.3f %.3f' % ('search ' + str(level), *stats))

    print('All titles', len(combined))
    print('original', measure(combined, lambda q, t: baseline(q, t, fuzz.token_set_ratio, 90)))
    print('current', measure(combined, matches_search))
    compare_words(list(typo_cases(combined)))
