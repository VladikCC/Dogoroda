"""Selection of featured models, independent of fuzzy search."""
from functools import lru_cache
import re
from urllib.parse import urlsplit

from .attributes import EDITION, ZOOM_KIT, build_profile
from .conditions import CATALOG_CONDITION, catalog_role
from .engine import group_products, price_key
from .models import Group, OfferInput
from .search import (CONSOLES, PERIPHERALS, cartridge_reference, normalized_terms,
                     query_spelling, requested_expansion, requests_accessory, title_matches)
from .rules.common import excluded


@lru_cache(maxsize=256)
def query_profile(query):
    return build_profile(OfferInput(0, query_spelling(query), 0))


def matches_query(query: str, offer: OfferInput) -> bool:
    wanted = query_profile(query)
    return _matches(wanted, offer, build_profile(offer))


# Broad brand or family queries can include related products. A part,
# bundle or special edition is comparable only if requested explicitly.
SECONDARY = re.compile(
    r'^(тросик|дождевик|москитная сетка|покрытие под бассейн|смазка|консистентная смазка|'
    r'декоративная панель|прокладка|щетк[аи] стеклоочистителя|половина корпуса|'
    r'ключ|ремкомплект|лестница|регулятор температуры|правая половина корпуса|левая половина корпуса|звукосниматель|пульт)\b')
SECONDARY_DESCRIPTION = re.compile(r'\b(?:remote player|shoulder strap|прошитый)\b')
SPECIAL_EDITIONS = re.compile(r'\b(?:digital edition|combo|kitof\d+)\b')
SUPPLY_PATH = re.compile(r'\b(?:aksessuary|accessories|pulty)\b')
SUPPLIES = re.compile(
    r'^(?:аккумуляторы?|сумк[аи]|адаптеры|(?:сетевое |автомобильное )?зарядное|(?:жидкий )?клей|'
    r'смазочное масло|утепленный конверт|филамент|пластиковая нить|(?:индукционный )?хотэнд|набор хотэндов)\b'
    r'|\b(?:автоматическая )?система подачи материала\b'
    r'|\b(?:etui|softcase|stand for|wireless adapter|uv \d+mm|usb dock|mount converter|lan-adapter)\b'
    r'|\b(?:connecting plate|music rest|bag|cable(?: \d+(?:\.\d+)?mm)?)$')


def secondary_match(wanted, actual, offer):
    if actual.tokens & {'фанатов', 'поклонников'} and not wanted.tokens & {'фанатов', 'поклонников'}:
        head = re.split(r'\bдля (?:фанатов|поклонников)\b', actual.title)[0]
        if not wanted.tokens.intersection(normalized_terms(head)):
            return True
    if len(wanted.tokens) > 1:
        if 'факты о мире' in actual.title and 'факты' not in wanted.tokens:
            return True
        if ', почему ' in actual.title and '?' in actual.title and 'почему' not in wanted.tokens:
            return True
    if ' — ' in actual.title:
        # A contributor to an anthology need not be the author of the book sought.
        title, _, authors = actual.title.rpartition(' — ')
        if ',' in authors and re.fullmatch(r'[а-я .-]+(?:, [а-я .-]+)+', authors):
            missing = wanted.tokens - set(normalized_terms(title))
            if missing and not all(missing.intersection(normalized_terms(a)) for a in authors.split(', ')):
                return True
    if len(wanted.tokens) == 1 and wanted.title.isascii() and wanted.title.isalpha():
        if (wanted.title in {'electronics', 'technologies', 'industries', 'company', 'systems'}
                and re.match(rf'^[a-z-]+ {wanted.title}\b', actual.title)):
            return True
        if SUPPLIES.search(actual.title.partition(' + ')[0]) and not SUPPLIES.search(wanted.title):
            return True
        if wanted.title not in {'accessories', 'filament'}:
            category = (offer.facts or {}).get('category')
            if actual.fields.get('catalog_role') or (category and catalog_role([str(category)])):
                return True
            # Only use category directories, never a product slug or referrer.
            if '/' in offer.url:
                try:
                    parent = urlsplit(offer.url).path.rstrip('/').rpartition('/')[0]
                except ValueError:
                    parent = ''
                if SUPPLY_PATH.search(parent.casefold()):
                    return True
    if actual.kind == wanted.kind == 'appliance' and re.search(r'\d{3,}-\d{2,}$', wanted.title):
        if re.search(rf'{re.escape(wanted.title.split()[-1])} [a-z]{{2,3}}$', actual.title):
            return True
    if actual.kind == 'computer' and 'компьютер' in actual.tokens:
        if re.search(r'/\d+w$', actual.title) and 'storage' not in actual.fields and 'ssd' not in actual.tokens:
            return True
    if actual.title.startswith('системный блок ') and len(actual.tokens) <= 3:
        return True
    if wanted.title == 'книга' and re.match(r'книга (?:учета|регистрации|отзывов|замечаний|канцелярская|прихода|кассира)\b', actual.title):
        return True
    if 'книга' in actual.tokens and not wanted.tokens & {'книга', 'книги'} and len(wanted.tokens) > 1:
        if re.search(r'\b(?:большая книга|книга заклинаний|из мира)\b', actual.title):
            return True
    if 'стихи' in wanted.tokens and 'сказки' in actual.tokens and 'сказки' not in wanted.tokens:
        return True
    if wanted.title == 'игра' and 'игра-купоны' in actual.title:
        return True
    if wanted.title in {'коробка', 'ящик'} and re.search(r'\b(?:чем|о|об|тексты|рисунки)\b', actual.title):
        return True
    if 'блокнот' in actual.tokens and 'блокнот' not in wanted.tokens:
        return True
    if 'степлер' in wanted.tokens and re.search(r'\+ (?:комплект )?скоб', actual.title) and '+' not in wanted.title:
        return True
    if len(wanted.tokens) == 1 and actual.title.startswith(wanted.title + ':'):
        return True
    if '18+' in actual.title and '18+' not in wanted.title:
        return True
    if actual.kind == 'furniture':
        if re.search(r'\bвар\.? \d+\w*\([lr]\)', actual.title):
            return True
        if '«' in wanted.title and '«' in actual.title:
            collection = wanted.title.split('«')[1].split('»')[0]
            if actual.title.split('«')[1].split('»')[0] != collection:
                return True
    if 'bundle' in actual.tokens and 'bundle' not in wanted.tokens:
        return True
    if wanted.tokens & CONSOLES and re.search(r'\b(?:digital edition|slim|pro) (?:\(\d{4}\) )?\([a-z]+ [a-z]+', actual.title):
        if not set(actual.title.rsplit('(', 1)[1].rstrip(')').split()) & wanted.tokens:
            return True
    if wanted.tokens & CONSOLES and '+' in actual.title:
        base, _, additions = actual.title.partition('+')
        if re.search(r'[\[(]ps\d\b', additions) and wanted.tokens <= set(normalized_terms(base)):
            return True
    if wanted.tokens & CONSOLES and re.search(r'\b[2-9] (?:геймпад|контроллер)', actual.title):
        if not re.search(r'\b[2-9] (?:геймпад|контроллер)', wanted.title):
            return True
    if match := SECONDARY.match(actual.title):
        if not set(match[1].split()) & wanted.tokens:
            return True
    if any(m[0] not in wanted.title for m in SECONDARY_DESCRIPTION.finditer(actual.title)):
        return True
    specific = bool(re.search(r'\d', wanted.title))
    if specific and any(m[0] not in wanted.title for m in SPECIAL_EDITIONS.finditer(actual.title)):
        return True
    if actual.kind == wanted.kind == 'photo' and 'kit' in actual.tokens and 'kit' not in wanted.tokens:
        return True
    if wanted.title == 'бумага' and 'туалетная' in actual.tokens:
        return True
    if specific and 'материнская' in wanted.tokens and re.search(r'\b(?:ii|iii|iv)(?:-csm)?\b', actual.title):
        if not re.search(r'\b(?:ii|iii|iv)(?:-csm)?\b', wanted.title):
            return True
    if actual.title.startswith('модуль ') and 'модуль' not in wanted.tokens and ' для ' in actual.title:
        if wanted.tokens - set(actual.title.partition(' для ')[0].split()):
            return True
    if 'конструктор' in wanted.tokens:
        # A collection name can refer to the packaging alone.
        packaging = re.search(r'\bв (?:ведре|коробке|чемодане)\b', actual.title)
        if (packaging and packaging[0] not in wanted.title
                and set(normalized_terms(wanted.title)) - set(normalized_terms(actual.title[:packaging.start()]))):
            return True
    return False


def _matches(wanted, offer, actual, *, strict=True):
    # A digitizer may fit only one panel revision. A device model and
    # diagonal alone do not identify the panel or even the device type.
    if strict and actual.kind == 'accessory' and 'тачскрин' in normalized_terms(actual.title):
        if not wanted.tokens.intersection({'планшет', 'планшета', 'смартфон', 'телефона'}):
            tail = re.split(r'\bтач[ -]?скрин\b', actual.title, maxsplit=1)[-1]
            if not re.search(r'\b(?=[a-z0-9-]*\d)[a-z0-9-]{6,}\b', tail.replace('inch', '')):
                return False
    if strict and actual.kind == 'phone' and 'iphone' in actual.tokens and 'storage' not in actual.fields:
        if re.fullmatch(r'(?:apple )?iphone ?\d+\w*(?: (?:pro|max|plus|mini|air))*', actual.title):
            return False
    if excluded(actual) or price_key(offer)[0] == float('inf'):
        return False
    if wanted.title == 'iphone' and 'iphone' not in normalized_terms(actual.title):
        return False
    if secondary_match(wanted, actual, offer):
        return False
    if not requests_accessory(wanted.title) and not wanted.tokens & {'кабель', 'адаптер', 'переходник'}:
        if re.match(r'(?:кабель|адаптер|аудио-видео кабель|переходник/адаптер|беспроводное зарядное устройство)\b',
                    actual.title):
            return False
    if wanted.tokens & CONSOLES or re.fullmatch(r'ps\d', wanted.title):
        if not wanted.tokens & (PERIPHERALS | {'игра', 'игры'}):
            if (actual.tokens & PERIPHERALS or re.search(r'[\[(]ps\d\b', actual.title)) and not re.search(
                    r'\b(?:приставка|консоль|playstation \d)\b.*(?:\+|slim|pro|\d+gb)|\bприставка\b', actual.title):
                return False
    if wanted.tokens & {'ryzen', 'core'} and not wanted.tokens & {'компьютер', 'ноутбук', 'моноблок'}:
        if actual.tokens & {'компьютер', 'ноутбук', 'моноблок'}:
            return False
    if wanted.title == 'диван' and 'тахта-кровать' in actual.tokens:
        return False
    if wanted.title.isdigit() and re.search(rf'\b[a-z]*{wanted.title}\.\d+\.\d+\b', actual.title):
        return False
    if actual.kind == 'accessory':
        if not requests_accessory(wanted.title) and not cartridge_reference(wanted.title, actual.title):
            return False
    elif wanted.kind != 'unknown' and actual.kind not in ('unknown', wanted.kind):
        return False

    # A model without a suffix means its base edition. A broad search
    # (e.g. "смартфон") can include any edition.
    if (wanted.fields.get('model') and actual.kind != 'accessory'
            and (wanted.tokens & EDITION) != (actual.tokens & EDITION)):
        return False
    if (actual.kind == 'phone' and actual.fields.get('model', '').endswith('+')
            and '+' not in wanted.title and wanted.fields.get('model')):
        return False
    for key in ('ram', 'storage', 'color', 'mass', 'volume', 'power'):
        if key == 'storage' and 'ssd' in wanted.tokens:
            # Search accepts both common capacity conventions. Grouping still
            # distinguishes exact model codes and the advertised capacities.
            continue
        if key in wanted.fields and wanted.fields[key] != actual.fields.get(key):
            return False

    if wanted.kind == 'games':
        if 'дополнение' in actual.tokens and not requested_expansion(wanted.tokens, actual.title):
            return False
        if wanted.title in ('манчкин', 'каркассон'):
            if actual.title.partition('/')[0].strip() not in (wanted.title, 'настольная игра ' + wanted.title):
                return False
    extra = set()
    for field in ('brand', 'color'):
        if value := actual.fields.get(field):
            extra.add(value)
    for field in ('storage', 'ram'):
        if value := actual.fields.get(field):
            extra.add(value if value.endswith('tb') else value + 'gb')
    return title_matches(wanted.title, actual.title, inaccuracy=0,
                         category=(offer.facts or {}).get('category', ''), extra=extra)


def complete_variant(profile):
    """Regional or radio variants can share the entire marketing name."""
    fields = profile.fields
    if profile.identifiers:
        return True
    if profile.kind == 'photo' and fields.get('bundle') == 'kit' and fields.get('brand') == 'canon':
        return bool(ZOOM_KIT.search(profile.title) and profile.tokens & {'usm', 'stm'})
    if profile.kind == 'phone' and 'iphone' in profile.tokens:
        if re.search(r'\b[mnf][a-z0-9]{4,7}/[a-z]\b', profile.title):
            return True
    if profile.kind in ('phone', 'tablet'):
        wifi_only = profile.kind == 'tablet' and 'wi-fi' in profile.tokens and not fields.get('network')
        return bool(fields.get('region') and (wifi_only or fields.get('sim')))
    if profile.kind == 'display' and 'проектор' in profile.tokens:
        return bool(fields.get('region'))
    return True


def featured_groups(query, offers, *, strict_variants=False):
    """Keep the cheapest exact card first. Collapse only complete triples or larger."""
    wanted = query_profile(query)
    profiles = {}
    by_title = {}
    eligible = []
    primary = None
    best_key = None
    for offer in offers:
        # Without feed metadata only the catalogue's condition can change
        # the profile for a repeated title. Keep this cache local to the batch.
        if offer.facts:
            p = build_profile(offer)
        else:
            signature = (offer.title, CATALOG_CONDITION.get(offer.shop))
            if signature not in by_title:
                by_title[signature] = build_profile(offer)
            p = by_title[signature]
        key = price_key(offer)
        if excluded(p) or key[0] == float('inf'):
            continue
        if (query and p.kind == 'accessory' and not requests_accessory(wanted.title)
                and not cartridge_reference(wanted.title, p.title)):
            continue
        # A higher price cannot replace the leader, but the offer must
        # still reach grouping. Include tie breakers for equal prices.
        if query and (best_key is None or key < best_key) and _matches(wanted, offer, p, strict=strict_variants):
            primary = offer
            best_key = key
        if strict_variants and not complete_variant(p):
            continue
        if strict_variants and offer.facts:
            # build_profile omits neutral defaults for ranking. For identity,
            # an explicit new condition or single pack still conveys evidence.
            facts = offer.facts or {}
            for key in ('region', 'color', 'bundle', 'edition', 'ram', 'storage', 'size', 'material', 'sim'):
                if facts.get(key) not in (None, ''):
                    p.fields['declared_' + key] = str(facts[key]).strip().casefold()
            for key in ('condition', 'pack_count'):
                if key not in p.fields and facts.get(key) not in (None, ''):
                    p.fields['declared_' + key] = str(facts[key]).strip().casefold()
        profiles[offer.id] = p
        eligible.append(offer)

    # A singleton here marks the highlighted card, never a collapsed pair.
    result = [Group(primary.id, [])] if primary else []
    for group in group_products(eligible, profiles_by_id=profiles, strict_identifiers=strict_variants):
        if group.offers_count < 3:
            continue
        if primary and primary.id == group.best_offer_id:
            result[0] = group
        elif not primary or primary.id not in group.other_offer_ids:
            result.append(group)
    return result


def strict_partition(offers):
    """Also return non-collapsible offers as singletons in the diagnostic API."""
    groups = featured_groups('', offers, strict_variants=True)
    members = {i for group in groups for i in [group.best_offer_id, *group.other_offer_ids]}
    prices = {offer.id: price_key(offer) for offer in offers}
    groups.extend(Group(o.id, []) for o in offers if o.id not in members)
    return sorted(groups, key=lambda group: prices[group.best_offer_id])
