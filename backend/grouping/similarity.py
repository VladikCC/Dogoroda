from rapidfuzz import fuzz

from .models import Decision, ProductProfile
from .rules import guard, rules_for
from .weights import Weights


WEIGHT = dict(brand=10, model=20, series=5, edition=15, ram=10, storage=10, color=5)
# Additional text may describe a different item. Only discount known presentation words.
DESCRIPTORS = {'беспроводные', 'электрический', 'новый', 'оригинальный', 'мобильный',
               'наушники', 'wireless', 'headphones', 'серии', 'телефон'}


def jaccard(left, right):
    shared = sum(min(left[k], right[k]) for k in sorted(left.keys() & right.keys()))
    total = sum(left.values()) + sum(right.values()) - shared
    return 100 * shared / total if total else 0


def verdict(score, threshold, confirmed, matches=()):
    if score >= threshold:
        reason = "weighted"
    elif score >= 85:
        reason = "confirmed" if confirmed else "unconfirmed"
    else:
        reason = "similar" if score >= 70 else "different"
    return Decision(reason in ("weighted", "confirmed"), reason, score, matches)


def features(p, weights):
    result = {f'{key}:{value}': WEIGHT.get(key, 5) for key, value in p.fields.items()
              if key != 'price_kind' and value != 'base'}
    for word in sorted(p.tokens - set(p.fields.values())):
        result[word] = weights.values.get(word, 1)
    return result


def align_descriptors(left, right):
    # Fuzzy text matching must never repair a model, quantity or variant.
    a, b = left.keys() - right.keys(), right.keys() - left.keys()
    for word in sorted(a):
        if not word.isalpha() or len(word) < 6:
            continue
        options = [(fuzz.ratio(word, other), other) for other in b
                   if other.isalpha() and len(other) >= 6 and {word, other} & DESCRIPTORS]
        if options and (best := max(options))[0] >= 90:
            other = best[1]
            b.remove(other)
            key = min(word, other)
            left[key] = right[key] = min(left.pop(word), right.pop(other))


def compare(a: ProductProfile, b: ProductProfile, weights: Weights) -> Decision:
    if early := guard(a, b):
        return early
    matches = tuple(sorted(a.fields.keys() & b.fields.keys()))
    if a.tokens == b.tokens:
        return Decision(True, 'variant_key', matches=matches)
    rules = rules_for(a)
    if rules.exact_only:
        return Decision(False, 'different_details', matches=matches)
    if a.kind == 'appliance':
        if a.tokens - {'электрический'} == b.tokens - {'электрический'}:
            return Decision(True, 'manufacturer_model', matches=matches)
    left, right = features(a, weights), features(b, weights)
    if sorted(left) > sorted(right):
        left, right = right, left
    align_descriptors(left, right)
    score = jaccard(left, right)
    if (left.keys() ^ right.keys()) - DESCRIPTORS:
        return Decision(False, 'unexplained_difference', score, matches)
    confirmed = all(p.sources.get('model') in ('feed', 'both') for p in (a, b))
    return verdict(score, rules.threshold, confirmed, matches)
