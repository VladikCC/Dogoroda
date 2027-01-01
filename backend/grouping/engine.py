from collections.abc import Sequence
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
import os
from pathlib import Path

from .attributes import build_profile
from .candidates import CandidateIndex, Stats
from .conditions import CATALOG_CONDITION
from .models import Group, OfferInput
from .rules import guard
from .similarity import compare
from .weights import Weights


DEFAULT_WEIGHTS = Weights.load(Path(os.environ.get('GROUPING_IDF', Path(__file__).with_name('idf.json'))))


def price_key(offer):
    try:
        price = Decimal(str(offer.price))
        if offer.currency == 'BYN' and price.is_finite() and price > 0:
            cents = int((price * 100).to_integral_value(rounding=ROUND_HALF_UP))
            if cents > 0:
                return cents, offer.shop, offer.url, offer.id
    except (InvalidOperation, ValueError):
        pass
    return float('inf'), offer.shop, offer.url, offer.id


def group_products(offers: Sequence[OfferInput], *, weights: Weights | None = None,
                   stats: Stats | None = None, profiles_by_id=None, strict_identifiers=False) -> list[Group]:
    weights = weights or DEFAULT_WEIGHTS
    stats = stats or Stats()
    index = CandidateIndex(stats)
    prices = {}
    singles = []
    profiles = {}
    parsed = {}
    for offer in offers:
        key = price_key(offer)
        prices[offer.id] = key
        if key[0] == float('inf'):
            singles.append([offer.id])
            continue
        signature = (offer.title, CATALOG_CONDITION.get(offer.shop),
                     json.dumps(offer.facts, sort_keys=True) if offer.facts else '')
        if signature not in parsed:
            p = profiles_by_id[offer.id] if profiles_by_id is not None else build_profile(offer)
            # Even identical titles must meet the category's minimum evidence.
            allowed = guard(p, p)
            if allowed is not None and not allowed.is_same:
                parsed[signature] = None
            else:
                # Vendor-only metadata must not create another comparison for
                # every seller. Retain every field that can affect a decision.
                identity = (p.kind, tuple(sorted(p.fields.items())), p.tokens,
                            p.identifiers, p.sources.get('model'))
                parsed[signature] = profiles.setdefault(identity, (p, []))[1]
        ids = parsed[signature]
        if ids is None:
            singles.append([offer.id])
        else:
            ids.append(offer.id)

    def strength(entry):
        p, _ = entry
        return (-len(p.identifiers), -len(p.fields), p.kind, sorted(p.fields.items()),
                sorted(p.tokens), sorted(p.identifiers), p.sources.get('model', ''))

    members, evidence = [], []
    for profile, ids in sorted(profiles.values(), key=strength):
        matches = []
        for group in index.lookup(profile):
            if strict_identifiers and profile.identifiers != evidence[group][0].identifiers:
                continue
            for other in evidence[group]:
                stats.comparisons += 1
                if not compare(profile, other, weights).is_same:
                    break
            else:
                matches.append(group)
                if len(matches) > 1:
                    break
        if len(matches) > 1:
            singles.extend([i] for i in ids)
            continue
        if not matches:
            matches.append(len(members))
            members.append([])
            evidence.append([])
        group = matches[0]
        members[group].extend(ids)
        evidence[group].append(profile)
        index.add(profile, group)

    result = []
    for ids in members + singles:
        ids.sort(key=prices.__getitem__)
        result.append(Group(ids[0], ids[1:]))
    result.sort(key=lambda g: prices[g.best_offer_id])
    return result
