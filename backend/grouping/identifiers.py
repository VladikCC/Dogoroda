import re

from .normalize import normalize_title


def check_digit(body):
    return str(-sum(int(d) * (3 if i % 2 == 0 else 1) for i, d in enumerate(reversed(body))) % 10)


def verified_ids(facts: dict) -> frozenset[tuple[str, str]]:
    result = set()
    for key in ('gtin', 'ean', 'upc', 'isbn'):
        if not facts.get(key):
            continue
        value = re.sub(r'[\s-]', '', str(facts[key])).upper()
        if key == 'isbn':
            if re.fullmatch(r'[0-9]{9}[0-9X]', value):
                total = sum((10 - i) * (10 if d == 'X' else int(d)) for i, d in enumerate(value))
                if total % 11:
                    continue
                body = '978' + value[:9]
                value = body + check_digit(body)
            if len(value) != 13 or not value.startswith(('978', '979')):
                continue
        if (len(value) in (8, 12, 13, 14) and value.isascii() and value.isdigit()
                and int(value) and check_digit(value[:-1]) == value[-1]):
            result.add(('gtin', value.zfill(14)))
    code = facts.get('manufacturer_code')
    if code and facts.get('brand') and facts.get('code_scope') == 'variant':
        result.add(('mpn', normalize_title(str(facts['brand'])) + ':' + str(code).strip().casefold()))
    return frozenset(result)
