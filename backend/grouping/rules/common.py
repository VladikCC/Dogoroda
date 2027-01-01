from dataclasses import dataclass

from ..models import Decision, ProductProfile


@dataclass(frozen=True)
class CategoryRules:
    required: tuple[str, ...] = ('brand', 'model')
    threshold: int = 95
    exact_only: bool = False


def excluded(p: ProductProfile) -> bool:
    f = p.fields
    if f.get('bundle') == 'kit' and not f.get('lens'):
        return True
    if f.get('bundle') in ('комплект', 'набор') and not f.get('contents') and p.kind != 'toys':
        return True
    return bool(p.conflicts or f.get('condition') or f.get('variant_scope')
                or f.get('price_kind') not in (None, 'catalog_min'))


def check_fields(a, b, required):
    left, right = a.fields, b.fields
    shared = left.keys() & right.keys()
    different = {k for k in shared if left[k] != right[k]}
    if a.kind != b.kind and 'unknown' not in (a.kind, b.kind):
        different.add('kind')
    aid, bid = dict(a.identifiers), dict(b.identifiers)
    if any(aid[k] != bid[k] for k in aid.keys() & bid.keys()):
        different.add('identifier')
    if different:
        return Decision(False, 'conflict', conflicts=tuple(sorted(different)))
    if excluded(a) or excluded(b):
        return Decision(False, 'incomparable', conflicts=tuple(sorted(a.conflicts | b.conflicts)))
    gaps = (left.keys() ^ right.keys()) - {'price_kind', 'appliance_series'}
    # An ISBN identifies the book edition even when both titles only list the ISBN.
    if not gaps and a.kind == b.kind == 'books' and any(
            key == 'gtin' and value.startswith(('0978', '0979'))
            for key, value in a.identifiers & b.identifiers):
        return Decision(True, 'verified_identifier', matches=tuple(sorted(shared)))
    gaps.update(set(required) - shared)
    if a.kind != b.kind:
        gaps.add('kind')
    if gaps:
        return Decision(False, 'missing', missing=tuple(sorted(gaps)))
    # Even a shared identifier cannot supply absent variant characteristics.
    if a.identifiers & b.identifiers and a.tokens == b.tokens:
        return Decision(True, 'verified_identifier', matches=tuple(sorted(shared)))
    return None
