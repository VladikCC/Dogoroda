from collections import defaultdict
from dataclasses import dataclass

from .attributes import MODEL


@dataclass
class Stats:
    comparisons: int = 0
    largest_bucket: int = 0
    limited: int = 0


class CandidateIndex:
    """Strong keys are exhaustive. Never scan an unbounded generic word bucket."""
    def __init__(self, stats, budget=100):
        self.buckets = defaultdict(set)
        self.stats = stats
        self.budget = budget

    @staticmethod
    def keys(p):
        yield from p.identifiers
        yield 'title', (p.title, p.variant)
        yield 'exact', (p.variant, p.tokens)
        yield 'details', p.variant
        if p.fields.get('model'):
            yield 'model', p.model_key
        for word in p.tokens:
            if MODEL.fullmatch(word) or (len(word) >= 5 and word.isalpha()):
                yield 'word', (p.kind, word)

    def add(self, profile, group):
        for key in self.keys(profile):
            bucket = self.buckets[key]
            bucket.add(group)
            self.stats.largest_bucket = max(self.stats.largest_bucket, len(bucket))

    def lookup(self, profile):
        result = set()
        weak = []
        for key in self.keys(profile):
            bucket = self.buckets.get(key)
            if bucket:
                if key[0] in ('model', 'word', 'details'):
                    weak.append((len(bucket), key[0], str(key[1]), bucket))
                else:
                    result.update(bucket)
        remaining = self.budget
        for size, _, _, bucket in sorted(weak):
            if size > remaining or (size > 12 and len(weak) > 1):
                self.stats.limited += 1
                continue
            result.update(bucket)
            remaining -= size
        return sorted(result)
