"""Small, explicit allowlist for optional data in search responses."""
import re

from grouping.conditions import catalog_role


def names(items):
    return [x['name'] for x in items or [] if isinstance(x, dict) and isinstance(x.get('name'), str)]


def product_facts(*, brand=None, categories=None, attributes=None, **extra):
    result = {k: v for k, v in extra.items() if isinstance(v, (int, str)) and v}
    if isinstance(brand, str) and brand.strip():
        result['brand'] = brand.strip()
    if categories:
        result['category'] = categories[-1]
        if role := catalog_role(categories):
            result['catalog_role'] = role
        if any(re.search(r'\b(?:б/у|бу|used|уцен\w*|восстановлен\w*)\b', c, re.I) for c in categories):
            result['condition'] = 'used'
        elif any(re.search(r'\bобмен\b', c, re.I) for c in categories):
            result['condition'] = 'exchange'
    values = {k: v for k, v in (attributes or {}).items() if isinstance(v, (str, int)) and v}
    if values:
        result['attributes'] = values
    return result or None
