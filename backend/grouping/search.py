"""Query matching shared by store filters and featured-offer selection."""
from functools import lru_cache
from html import unescape
import re

from rapidfuzz import fuzz
from rapidfuzz.distance import JaroWinkler, OSA

from .normalize import BRANDS, COLORS, SYNONYMS, UNITS, normalize_title


# "для" alone is not evidence of an accessory (e.g. смеситель для кухни).
ACCESSORY = re.compile(
    r'\b(?:чех(?:ол|лы|ла|лов)|стекл[оа]|стекол|case|book cover|bumper|bumpercase|screen protector|'
    r'накладк[аи]|бампер|пленк[аи]|ремеш(?:ок|ки)|аксессуар(?:ы)?|манжет[аы]|'
    r'наматрасник\w*|тачпад|бленда|крышка на объектив|мешок[- ]счетчик|набор счетчиков|'
    r'lcd-панель|плинтус|струн[аы]|фильтр|кронштейн|комплект крышек|набор комплектующих|'
    r'запчаст\w*|картридж(?:и|а|ей|у|ем|ами|ах|е)?|пробка (?:термоса|бутылки|фляги)|кабель-канал)\b|'
    r'\b(?:крышка|подставка|щетка|фильтр\w*|блок питания|нагнетатель|коврик|держатель|'
    r'насадк[аи]|трубка|шланг|аккумулятор|батарейный блок|амбу[шщ]юр\w*|батарея|'
    r'защита|карандаш|адаптер|сумка|зарядн\w* устройство)\b.*?\b(?:для|for)\b'
)
SUPPLY = re.compile(
    r'\b(?:пробка|коврик|держатель|аккумулятор|щетка|блок питания|адаптер|батарея|сумка|крышка|'
    r'шланг|насадк[аи]|подставка|амбу[шщ]юр\w*|зарядное устройство)\b'
)
DEVICE_TARGET = re.compile(r'\b(?:для|for) (?:apple |samsung )?(?:iphone|nothing phone|galaxy|pixel) \(?\w*\d')
REPAIR_PART = re.compile(
    r'\b(?:тач[ -]?скрин|дигитайзер|шлейф|dock connector|mainboard sticker|набор винтов|'
    r'задняя крышка|боковая рамка|anti dust net cover|кнопка \(?(?:home|power)\b)\b')
# Product words which identify intent even without a model number.
ALIASES = {
    'мышка': 'мышь', 'женское': 'женщин', 'женская': 'женщин', 'женский': 'женщин',
    'мужское': 'мужчин', 'мужская': 'мужчин', 'мужской': 'мужчин',
    'электрочайник': 'чайник', 'шина': 'шины', 'шину': 'шины', 'игры': 'игра', 'игр': 'игра',
    'макрообъектив': 'объектив', 'телевизоры': 'телевизор', 'холодильники': 'холодильник',
    'наушников': 'наушники', 'стекол': 'стекло', 'стекла': 'стекло', 'чехлы': 'чехол',
    'смартфона': 'смартфон', 'телефона': 'смартфон', 'телефонов': 'смартфон',
    'струна': 'струны', 'книг': 'книга', 'kitten': 'котят', 'puppy': 'щенков',
    'черные': 'black', 'кухонный': 'кухни', 'кухонная': 'кухни',
    'картриджей': 'картридж', 'картриджи': 'картридж', 'кистей': 'кисть', 'кисти': 'кисть',
    'стены': 'стен', 'барби': 'barbie', 'фены': 'фен', 'маршрутизатор': 'роутер',
    'стирально': 'стиральная', 'электрогитары': 'электрогитара',
    'белые': 'white', 'серые': 'gray', 'case': 'чехол',
    'объективы': 'объектив', 'микрофоны': 'микрофон', 'мояпервкнига': 'книга',
    'шариковые': 'шариковая', 'гелевые': 'гелевая', 'пропись': 'прописи',
    'конструктором': 'конструктор', 'сказка': 'сказки', 'сказок': 'сказки',
    'тач': 'тачскрин', 'аристон': 'ariston',
}
TOOL_TYPES = frozenset({'насос', 'компрессор', 'дрель', 'перфоратор', 'шуруповерт', 'лобзик',
                        'шлифмашина', 'фрезер', 'генератор', 'гайковерт', 'пила'})
PROTECTED = {'pro', 'max', 'plus', 'lite', 'ultra', 'mini', 'fe', 'ti', 'super', 'se', 'air'}
GALAXY_CODE = re.compile(r'[aszm]\d{2}\+?')
NUMBER = re.compile(r'\d')
MODEL_PREFIX = re.compile(r'\b(iphone|rtx|gtx|pixel|buds)(?=\d)')
PAPER_SIZE = re.compile(r'\bа(?=[0-9]\b)')
MIXED_WORD = re.compile(r'\b(?=[a-zа-я]*[a-z])(?=[a-zа-я]*[а-я])[a-zа-я]{4,}\b')
LOOKALIKES = str.maketrans('асеорху', 'aceopxy')
AUTHOR_GENITIVE = re.compile(
    r'\b(?:сказки|стихи|стихотворения|повести|рассказы|поэмы|басни|сочинения) '
    r'(?:[а-я]\.\s*){0,2}([а-я]{3,}(?:ов|ев|ин))а\b')
WORDS = re.compile(r'\w+(?:\.\d+)?(?:×\d+(?:\.\d+)?)*\+*')
DIM = re.compile(r'\b(\d+(?:\.\d+)?(?:×\d+(?:\.\d+)?)+)(?:ок|ож|см|cm|мм|mm)?\b')
PAIR = re.compile(r'\b(\d{1,3})(?:gb)?/(\d{1,4})(gb|tb)?\b')
TIRES = re.compile(r'\b(\d{3})/(\d{2})\s*[rр]\s*(\d{2})\b')
CODE = re.compile(r'\b[a-zа-я]{1,6}-\d[\w-]*\b')
_SPELLING_MAP = {**SYNONYMS, **ALIASES, **COLORS}
SPELLINGS = {
    name: tuple(alias for alias, target in _SPELLING_MAP.items() if target == name and alias != name)
    for name in set(_SPELLING_MAP.values())
}


def memory(match):
    return match[1] + 'gb ' + match[2] + (match[3] or 'gb')


def terms(text):
    return normalized_terms(normalize_title(text))


TRANSLITERATION = {
    'галакси': 'galaxy', 'гэлакси': 'galaxy', 'ксиаоми': 'xiaomi', 'сяоми': 'xiaomi',
    'редми': 'redmi', 'макита': 'makita', 'плейстейшен': 'playstation', 'асус': 'asus',
    'бразер': 'brother', 'филипс': 'philips', 'хонор': 'honor',
    'либхер': 'liebherr', 'либхерр': 'liebherr',
    'бош': 'bosch', 'райзен': 'ryzen', 'сони': 'sony', 'никон': 'nikon',
}
PHONE_SUFFIX = {'про': 'pro', 'макс': 'max', 'мини': 'mini', 'ультра': 'ultra', 'плюс': 'plus'}
KEYS = 'qwertyuiop[]asdfghjkl;\'zxcvbnm,.'
RUSSIAN = 'йцукенгшщзхъфывапролджэячсмитьбю'
LAYOUT = str.maketrans(KEYS + RUSSIAN, RUSSIAN + KEYS)
CYRILLIC = str.maketrans('aceopxy', 'асеорху')
KNOWN = BRANDS.keys() | SYNONYMS.keys() | TRANSLITERATION.keys() | {'galaxy', 'pixel', 'redmi'}


@lru_cache(maxsize=1024)
def query_spelling(query):
    # Only switch the keyboard for a known name, never for a product code.
    def replace(match):
        word = match[0].casefold()
        for candidate in (word, word.translate(CYRILLIC), word.translate(LOOKALIKES), word.translate(LAYOUT)):
            if candidate == word and word in SYNONYMS and word not in BRANDS:
                return match[0]
            if candidate in KNOWN:
                return TRANSLITERATION.get(candidate, SYNONYMS.get(candidate, candidate))
        return match[0]

    text = re.sub(r'\b[a-zа-я]{4,}\b', replace, query, flags=re.I)
    text = re.sub(r'\bайфон(?=\d)', 'iphone ', text, flags=re.I)
    if 'контур плюс' in text.lower():
        text = re.sub(r'\bконтур плюс\b', 'Contour Plus', text, flags=re.I)
        text = re.sub(r'\bуан\b', 'One', text, flags=re.I)
    if re.search(r'\b(?:galaxy|samsung|iphone|pixel|redmi|xiaomi)\b', text, re.I):
        text = re.sub(r'\b[а-я]+\b', lambda m: PHONE_SUFFIX.get(m[0].lower(), m[0]), text, flags=re.I)
        text = re.sub(r'\b([асм])(?=\d{2}\b)', lambda m: {'а':'a','с':'s','м':'m'}[m[1].lower()], text, flags=re.I)
    text = re.sub(r'\bпс\s*([345])\b', r'playstation \1', text, flags=re.I)
    if 'playstation' in text.lower():
        text = re.sub(r'\bслим\b', 'slim', text, flags=re.I)
    return text if text.casefold() != query.casefold() else query


@lru_cache(maxsize=8192)
def search_spelling(title):
    def known_brand(match):
        word = match[0].translate(LOOKALIKES)
        if word in BRANDS:
            return word
        native = match[0].translate(CYRILLIC)
        if native in ('оригинал', 'копия', 'аналог', 'реплика'):
            return native
        return SYNONYMS.get(native, match[0])

    if ' м' in title and re.search(r'\b[a-z]{3,}(?:/[а-я]+)? м\d\b', title):
        title = re.sub(r'\bм(?=\d\b)', 'm', title)
    if 'настолка' in title:
        title = re.sub(r'\bнастолка\b', 'настольная игра', title)
    if 'метр' in title:
        title = re.sub(r'\b(\d+(?:\.\d+)?) метр(?:а|ов)?\b',
                       lambda m: normalize_title(m[1] + ' м'), title)
    if 'е' in title and ('ламп' in title or 'цокол' in title):
        title = re.sub(r'\bе(?=\d{2}\b)', 'e', title)
    if 'а' in title and PAPER_SIZE.search(title):
        title = PAPER_SIZE.sub('a', title)
    return MIXED_WORD.sub(known_brand, title)


@lru_cache(maxsize=8192)
def normalized_terms(text):
    if 'айфон' in text:
        text = re.sub(r'\bайфон(?=\d)', 'iphone ', text)
    if 'степлер' in text:
        # In a stapler's capacity "л." denotes sheets, not litres.
        text = re.sub(r'\b(?:на|до) (\d+?)(?:000ml| лист(?:ов|а)?)?\b', r'до \1', text)
    if 'тач' in text:
        text = re.sub(r'\bтач[ -]скрин\b', 'тачскрин', text)
    if 'радиосистема' in text:
        text = re.sub(r'\bрадиосистема микрофонная\b', 'радиосистема микрофон', text)
    if 'пол лам' in text:
        text = re.sub(r'\bпол лам\b', 'ламинат', text)
    text = MODEL_PREFIX.sub(r'\1 ', text) if MODEL_PREFIX.search(text) else text
    if 'грунт-концентрат' in text:
        text = re.sub(r'\bгрунт-концентрат\b', 'грунтовка концентрат', text)
    if 'эл' in text:
        text = re.sub(r'\b(\d+)эл\b', r'\1 эл', text)
    if 'дверь' in text:
        text = re.sub(r'\b(дверь)(?=[a-z])', r'\1 ', text)
    if 'гаррипоттер' in text:
        text = re.sub(r'\bгаррипоттер\b', 'гарри поттер', text)
    if 'дуб-' in text:
        text = re.sub(r'\bдуб-(?=\d)', 'дуб ', text)
    if 'скоб ы' in text:
        text = re.sub(r'\bскоб ы\b', 'скобы', text)
    if 'w-' in text:
        text = re.sub(r'\b(\d{1,2}w)-(\d{2})\b', r'\1\2', text)
    if '/' in text:
        text = TIRES.sub(r'\1/\2 r\3', text)
        # A slash in a tyre size or product reference isn't a RAM/storage separator.
        if not TIRES.search(text) and not is_accessory(text) and not re.search(r'\b(?:шин[аы]|степлер|скобы|зимние|летние|всесезонные)\b', text):
            text = PAIR.sub(memory, text)
    if '+' in text:
        text = re.sub(r'\b(\d{1,3})(?:gb)?\s*\+\s*(\d{2,4})(gb|tb)\b', r'\1gb \2\3', text)
    if 'inch' in text:
        text = re.sub(r'\b(\d+)inch\b', r'\1', text)
    if '×' in text:
        text = DIM.sub(r' \1 ', text)
    if '-' in text:
        text = CODE.sub(lambda m: m[0].replace('-', ''), text)
    words = WORDS.findall(text)
    return tuple(COLORS.get(w, ALIASES.get(w, w)) for w in words)


@lru_cache(maxsize=8192)
def is_accessory(text):
    if REPAIR_PART.search(text) or re.search(r'\b(?:iphone|galaxy)\s*\w*\d\w* передняя камера$', text):
        return True
    # Glass can describe material, and a filter can be built into a tap.
    # Continue scanning for independent accessory markers.
    for marker in ACCESSORY.finditer(text):
        head = text[:marker.start()]
        if marker[0] == 'стекло' and re.search(r'\b(?:холодильник|вытяжка|варочная (?:панель|поверхность)|люстра|бра|стол|светильник)\b', text):
            if not re.search(r'\b(?:защитное стекло|стекло для|сменное стекло)\b', text):
                continue
        if marker[0].startswith('картридж') and re.search(r'\bручка\b.*\b\d+ $', head):
            continue
        if marker[0] == 'фильтр' and (re.search(r'\bсетевой $', head) or text.startswith(('фильтр сетчатый ', 'фильтр сетчатый-'))):
            continue
        if (marker[0] == 'фильтр' and not head and 'песочный' in text
                and re.search(r'\bм[³3]/ч(?:ас)?\b', text) and not re.search(r'\b(?:для|сменный)\b', text)):
            continue
        if marker[0].startswith('фильтром') and re.search(r'\bкран\b.*\bс $', head):
            continue
        break
    else:
        return bool(DEVICE_TARGET.search(text))
    if marker[0] == 'коврик для' and re.match(r'коврик для (?:йоги|спорта|фитнеса|гимнастики)\b', text[marker.start():]):
        return False
    if marker[0] == 'бампер' and 'коляска' in head and re.search(r'(?:\+|\bс)\s*$', head):
        return False
    if marker[0] == 'аксессуары' and re.search(r'\bкукла\b', head) and re.search(r'[+,]\s*$', head):
        return False
    # Distinguish a watch with a strap from a strap for a watch.
    if re.search(r'\b(?:часы|watch)\b', head) and marker[0].startswith('ремеш'):
        return False
    if marker[0] == 'case' and (
            re.search(r'\bwatch\b.*\b(?:alumini?um|titanium|steel|alloy) $', head)
            or re.search(r'\b(?:наушники|airpods|earbuds)\b.*\bwith .*charging $', head)):
        return False
    if marker[0].startswith('манжет') and re.search(r'\bтонометр\b', head):
        return False
    if marker[0].startswith('чех') and re.search(r'\b(?:электро)?гитара\b.*\+', head):
        return False
    if re.search(r'(?:\bс|\+)\s+(?:\w+\s+)?$', head) and re.search(
            r'\b(?:смартфон|планшет|гитара|ноутбук|фотоаппарат|объектив|автокресло)\b', head):
        return False
    return True


@lru_cache(maxsize=8192)
def requests_accessory(query):
    return (is_accessory(query) or bool(SUPPLY.search(query))
            or bool(re.search(r'\b(?:камера|разъем|винты|кнопка|рамка|lcd|коннектор|тач)\b', query)))


def accessory_models(text):
    # Bind a suffix to its own model. "Ultra Hybrid" may be the case name,
    # and "14 Pro/15/16" lists three different supported devices.
    return set(re.findall(
        r'(?<![\w-])([a-z]?\d{1,2}[a-z]?)\b\)?(\+|\s+(?:pro (?:max|xl)|pro|plus|ultra|fe|mini|lite|max|xl)\b)?',
        re.sub(r'\biphone(?=\d)', 'iphone ', text)))


# A purpose or audience can precede the actual brand/model in a product title.
COMPATIBILITY = re.compile(
    r'\b(?:для(?!\s+(?:дома|лица|стрижки|йоги|фитнеса|гимнастики|спорта|филамента|дверей|раздвижных дверей|выполнения|рисования|умыва(?:льника|ния)|игр и стрима|работы и офиса|воды|кормления|измерения|душа|ванны|волос|тела|овощей|фруктов|'
    r'мальчиков|девочек|детей|двойни|ног|фанатов|поклонников|подогрева посуды|дошкольников|начальной школы)\b)|for)\b'
)
PHONE_SUPPLIES = {'кабель', 'переходник', 'зарядка', 'зарядное', 'наушники', 'адаптер'}


def cartridge_reference(query, title):
    """A cartridge can have its own OEM reference before a list of compatible printers."""
    if title.startswith('фильтр ') and re.fullmatch(r'[a-z]{1,4}\d{1,4}-\d{4,}[a-z]?', query):
        return bool(re.search(rf'(?<![\w-]){re.escape(query)}(?![\w-])', title))
    if not title.startswith('картридж '):
        return False
    head = re.split(r'\b(?:для|for|аналог|совместим\w*|универсальн\w*|universal)\b', title, maxsplit=1)[0]
    required = set(normalized_terms(query))
    # CS-CF453A is a different manufacturer's part number from CF453A.
    codes = {part.replace('-', '') for part in re.findall(r'[a-z0-9]+(?:-[a-z0-9]+)*', head)
             if NUMBER.search(part) and re.search('[a-z]', part)}
    return bool(required & codes and required <= set(normalized_terms(head)))


def branded_part(brand, title):
    """Brand on the part itself, before any compatibility clause."""
    head = COMPATIBILITY.split(title, maxsplit=1)[0].strip()
    if re.match(rf'^манжета (?:универсальная )?{re.escape(brand)} (?:\d+mm|размер |[a-z]+ cuff )', head):
        return True
    if re.search(r'\b(?:universal|универсальн\w*|аналог|совместим\w*)\b', title):
        return False
    name = re.escape(brand)
    if re.match(rf'^водонепроницаемый чехол {name} [a-z]{{3,5}}-[a-z]+\d+\b', head):
        return True
    if re.fullmatch(rf'клей-карандаш {name}(?: [a-z]+)?', head):
        return True
    if re.match(rf'^адаптер {name} \d+/\d+', head) and re.search(r'\(\d{8,}\)', title):
        return True
    if re.search(rf'\bаккумулятор {name} (?=[a-z0-9]*\d)[a-z0-9]{{9,14}}\b', title):
        return True
    if re.match(rf'^(?:кронштейн|бленда|фирменный чехол) {name} [a-z]{{1,5}}-', head):
        return True
    if re.search(rf'\b(?:аккумулятор|насадка (?:\w+ ){{1,3}}для .+ привода) {name} (?:[a-z]{{2,}} \d+v|\d{{8,}}|m\d+ [a-z]+-)', title):
        return True
    if re.search(rf'\b(?:защитная пленка|фильтр|чехол - клавиатура|манжета) {name}(?: \w+)?(?: \([a-z0-9]+\))? для .*\b{name}\b', title):
        return True
    if re.search(r'\bоригинал(?:ьный|ьная)?\b', title) and not re.search(r'\bкак оригинал\b', title):
        return bool(re.search(rf'\b{name}\b', title) and not (set(terms(title)) & BRANDS.keys() - {brand}))
    if brand == 'samsung' and not (set(terms(title)) & BRANDS.keys() - {brand}) and re.search(r'\b(?:ef-[a-z]+\d+[a-z0-9]+|ep-[a-z]+\d+[a-z0-9]*|wmn-[a-z0-9]+)\b', title):
        return True
    if re.match(rf'^картридж {name} (?:[a-z]+ )?\d{{1,4}}[a-z]{{0,3}}\b', head):
        return True
    # Some catalogs prepend a category to an otherwise self-contained title.
    if re.search(rf'\bкартридж {name} [a-z]{{1,6}}-[a-z0-9-]*\d', title):
        return True
    # A model range or a second brand before the *target* device is
    # different evidence from just "чехол Samsung A04".
    if re.match(rf'^{name} (?:[a-z]+ ){{1,4}}(?:case|cover)\b', head):
        return True
    if re.match(rf'^(?:чехол|ремешок)\b.*?\b{name}\b', title):
        if re.search(rf'\b{name}\b.*?\b(?:case|cover|band)\b.*?\b{name}\b', title):
            return True
        if re.fullmatch(rf'ремешок {name} [a-z]+(?: band)?', head):
            return True
        if re.search(rf'\b{name}\b.*?\bef-[a-z]+\d+[a-z0-9]+\b', title):
            return True
    if re.fullmatch(rf'(?:защитная пленка|защитное стекло|ремешок) {name}', head):
        return True
    if re.fullmatch(rf'{name} [a-z ]+ (?:case|cover)', head):
        return True
    return bool(re.match(
        rf'^(?:картридж|бленда|аккумулятор|(?:\w+ ){{0,2}}зарядное устройство) {name} '
        r'[a-z]{1,6}-[a-z0-9-]*\d', head))


CONSOLES = {'playstation', 'xbox', 'nintendo'}
PERIPHERALS = {'dualsense', 'dualshock', 'headset', 'controller', 'геймпад', 'руль', 'гарнитура', 'контроллер'}
APPLIANCE_PARTS = re.compile(
    r'\b(?:пружина|замок|насос|таймер|шкив|сальник|терморегулятор|амортизаторы?|уплотнитель|'
    r'уплотнение|щиток|полка|шланг|двигатель|тэн|датчик|камера сливного насоса)\b')


def platform_only(title):
    """Compatibility in a game listing, as opposed to a console bundle."""
    if re.search(r'\b(?:приставка|консоль|геймпад|контроллер)\b', title):
        return False
    return bool(re.search(r'[\[(]xbox\b|\bна xbox series\b|\bподдержкой playstation\b|'
                          r'\bхиты playstation\b|\bтолько для ps vr\b', title))


# A make following an adapter mount, a third-party label or an appliance
# in a spare part description denotes compatibility, not the manufacturer.
TARGET_ONLY = re.compile(
    r'^(?:коннектор [a-z]+ |тросик .+ [a-z]+ |радиосинхронизатор [a-z]+ |deck[s]?aver |'
    r'вал заряда .+/|шнур к блоку питания|акб .+, [a-z]+$|[a-z]+/[a-z]+ .+ |'
    r'регулятор температуры в |электронные модули стиральных машин|канцелярский набор )')

# When an inflected noun is the object of a preposition, a fuzzy
# match must not turn a holder or cover into the device itself.
INDIRECT = re.compile(r'^(?:зажим|крепление|наволочка|футляр|держатель|крышка|насадка|чехол) (?:для|на) ')



def requested_expansion(required, title):
    if required & {'дополнение', 'дополнения'}:
        return True
    # A subtitle distinguishes a named expansion from its parent game.
    name = title.removeprefix('дополнение ').partition('дополнение к игре')[0].strip(' .')
    parts = re.split(r'[:.]\s+', name, maxsplit=1)
    if len(parts) != 2:
        return False
    subtitle = set(normalized_terms(parts[1])) - {'для', 'и', 'for'}
    return bool(subtitle - set(normalized_terms(parts[0]))) and subtitle <= required


@lru_cache(maxsize=16384)
def compatible(query, title):
    required, words = set(normalized_terms(query)), set(normalized_terms(title))
    if 'книга' in required and title.startswith(('конспект книги ', 'пересказ книги ', 'обзор книги ')):
        if title.split()[0] not in required:
            return False
    if ' под ' in title and title.startswith(('тумба ', 'подставка ', 'стойка ')):
        if title.split()[0] not in required and required <= set(normalized_terms(title.partition(' под ')[2])):
            return False
    if not TOOL_TYPES.isdisjoint(words) and not required & PROTECTED and words & PROTECTED:
        # Keep a version suffix attached to its own alphanumeric model.
        for code in re.findall(r'\b([a-z]{1,5}\d{2,}) (?:pro|max|ultra|lite)\b', title):
            if code in required:
                return False
    if 'предоплата онлайн' in title:
        return False
    if 'монитор' in required and 'monitor' in words and 'монитор' not in words:
        if re.search(r'\b(?:baby|temperature|humidity|pressure|heart rate|air quality) monitor\b|'
                     r'\bmonitor (?:light bar|arm|mount|stand)\b', title):
            return False
    if 'дополнение к игре' in title and not requested_expansion(required, title):
        return False
    if title.startswith('модуль ') and 'модуль' not in required and ' для ' in title:
        if (required & words) - set(normalized_terms(title.partition(' для ')[0])):
            return False
    if 'смартфон' in required and any(w.endswith('gb') for w in required):
        if 'iphone' in required and not required & PROTECTED and words & PROTECTED:
            if not PROTECTED.isdisjoint(normalized_terms(title.partition(' + ')[0])):
                return False
        for shade in re.findall(r'\b(?:угольно|темно|светло|небесно)-(\w+)\b', title):
            if COLORS.get(shade) in required and '-' + shade not in query:
                return False
    if 'oil' in required and 'масло' in required:
        if any(m[0] not in title for m in re.finditer(r'\b[a-z]+ oil\b', query)):
            return False
    # A two-letter series label directly following the make must not
    # jump across an intervening model prefix.
    if len(required) >= 3 and query[-2:].isalpha() and query[-2:].isascii():
        if series := re.search(r'\b([a-z]{3,}) ([a-z]{2})$', query):
            if re.search(rf'\b{series[1]} [a-z]{{2}} {series[2]} \d', title):
                return False
    if '(' in query and '(' in title and re.match(r'^[a-z ]+\(', query):
        head = query.partition('(')[0].strip()
        if re.search(rf'\b{re.escape(head)} (?:ii|iii|iv|v|vi|\d+)\b', title):
            return False
    if 'конструктор' in required and '«' in query and '«' in title:
        if query.split('«')[1].split('»')[0] not in title.split('«')[1].split('»')[0]:
            return False
    if INDIRECT.match(title) and query not in BRANDS and title.split()[0] not in required and not requests_accessory(query):
        return False
    if 'без' in words and 'без' not in required and required & {'мешки', 'мешок', 'мешка'} and 'без мешка' in title:
        return False
    if len(required) == 1:
        if query.isascii() and query.isalpha() and TARGET_ONLY.search(title) and not title.startswith(query + ' '):
            return False
        if query in BRANDS and ('rm-' in title or '/' in title) and re.search(r'\b(?:универсальный )?rm-[a-z]+\d+\+?$|\b(?:nx|eos)/[мm]\d+$', title):
            return False
        if query.endswith(('ов', 'ев', 'ин', 'ский', 'цкий')) and '-' in title and re.search(rf'\b[а-я]+-{query}\b', title):
            return False
        if title.startswith('дополнение ') and 'дополнение' not in required:
            return False
        if re.match(r'(?:пополнение кошелька|демонстрация|подарочный сертификат|интеграция)\b', title):
            if query not in title.split()[:1]:
                return False
        if required & CONSOLES and words & {'светильник', 'коврик', 'руль', 'lego', 'кейс'}:
            return False
        if query in BRANDS and re.search(rf'\bcover {query}\b', title):
            return False
        if ('stand' in words and query.isascii() and query.isalpha() and query in words
                and query not in COLORS.values() and query not in PROTECTED and query != 'stand'):
            # A third-party stand lists the target make and model after its
            # own revision. Do not treat a colour or the revision as a make.
            if re.match(rf'^\w+ stand (?:ext\.? )?(?:mk\d+ )?{query} [a-z0-9]', title):
                return False
        if query == 'apple' and re.search(r'\bapple green\b', title):
            return False
    if len(required) == 1 and query.isascii() and query.isalpha() and APPLIANCE_PARTS.search(title):
        appliance = re.search(r'\b(?:стиральн\w*|посудомоечн\w*|холодильник\w*|духов\w* шкаф\w*|водонагревател\w*|пылесос\w*|пмм)\b',
                              title)
        multi_brand = re.search(rf'\b(?:[a-z]+[,/] ?{query}|{query}[/,] ?[a-z]{{4,}})\b', title)
        if appliance or multi_brand:
            return bool(appliance and not multi_brand and 'оригинал' in words
                        and 'аналог' not in words and 'как оригинал' not in title)
    if len(required) == 1 and query in BRANDS:
        if re.match(r'(?:вал заряда|барабан|фотобарабан|тонер)\b', title) and re.search(
                r'\b(?:универсальн\w*|charge roller|к |совместим\w*|[a-z]+ phaser)\b', title):
            return False
        if 'объектив' in words and re.search(rf'\bобъектив [a-z]+ .+\b{query} (?:e|nx|ef|rf|f|z)\b', title):
            if not re.search(rf'\bобъектив {query}\b', title):
                return False
    if 'люлька' in required:
        # A single-letter series suffix is attached to the preceding name.
        for series in re.findall(r'\b[a-z]{2,} [a-z]\b', query):
            if not re.search(rf'\b{series}\b', title):
                return False
    if '-' in title:
        for base in re.findall(r'\b([a-z]+\d{3,}[a-z]+)-\d+\b', title):
            if base in required and f'{base}-' not in query:
                return False
    if required & CONSOLES:
        if len(required) == 1 and (platform_only(title) or
                (words & PERIPHERALS and re.search(r'[\[(]xbox\b', title) and 'консоль' not in words)):
            return False
        if any(NUMBER.search(w) for w in required) and words & PERIPHERALS and not required & PERIPHERALS:
            if not re.search(r'\b(?:приставка|консоль)\b|\+|\bс геймпадом\b|'
                             r'[\[(]\d+ (?:геймпада|геймпадов|контроллера|контроллеров)\b', title):
                return False
    if 'ryzen' in required and 'pro' not in required and re.search(r'\bryzen \d pro \d', title):
        if any(w[0].isdigit() and len(w) >= 4 for w in required):
            return False
    if 'объектив' in words and '-' in query:
        for span in re.findall(r'\b\d+-\d+(?=mm\b|\b)', query):
            if not re.search(rf'\b{span}(?:mm)?\b', title):
                return False
    if 'объектив' in words and 'mm' in title and '-' in title:
        for start in re.findall(r'\b(\d+)-\d+mm\b', title):
            if start in required and start + '-' not in query:
                return False
    if 'объектив' in required:
        # A zoom ending at 20 mm is not the 20 mm prime.
        for focal in re.findall(r'(?<![\w-])(\d+(?:\.\d+)?)mm\b', query):
            if re.search(rf'\d\s*[-–]\s*{re.escape(focal)}mm\b', title):
                return False
    if 'кольцо' in required and 'переходное' in required and 'на' not in required:
        if (required - set(terms(title.partition(' на ')[0]))) & words:
            return False
    if required == {'крем'} and re.search(r'\bкрем-(?:мыло|гель)\b', title):
        return False
    if required == {'ручка'} and re.search(r'\b(?:ручка-корректор|корректор- *ручка|^стержень)\b', title):
        return False
    if required == {'ламинат'} and re.search(r'\bподложка\b.*\bпод ламинат\b', title):
        return False
    if required & BRANDS.keys() and not required & {'клавиатура', 'мешок', 'ручка', 'шланг'}:
        if re.match(r'(?:клавиатура ноутбука|(?:мешок|ручка шланга) пылесоса)\b', title):
            return False
    if required & BRANDS.keys() and not required & {'кольцо', 'адаптер', 'переходник', 'переходное'}:
        if 'адаптер' in words and 'фотоаппарат' not in words:
            if re.search(r'\bадаптер\b.*\b(?:m42|горячий башмак)\b', title):
                return False
            if 'eos' in required and 'ef-eos' in title:
                return False
        if re.search(r'\b(?:переходное кольцо|кольцо переходное|переходник с|адаптер .+ \(.* - )\b', title):
            return False
    if required == {'apple'} and 'кабель' in words and (words & BRANDS.keys()) - {'apple'}:
        return False
    if ('pro' in required and 'max' not in required and 'max' in words
            and not requests_accessory(query)):
        # A suffix belongs to the model immediately before it, not to
        # a different item in the bundle (e.g. AirPods Max).
        for generation in re.findall(r'\b(?:iphone\s*)?([a-z]?\d+) pro\b', query):
            if re.search(rf'\b(?:iphone\s*)?{generation} pro max\b', title):
                return False
    if (requests_accessory(query) and required & {'iphone', 'samsung', 'galaxy', 'phone', 'pixel', 'redmi'}
            and any(NUMBER.search(w) for w in required)):
        # A Pro/Plus/Ultra case generally doesn't fit a base model.
        if not accessory_models(query).issubset(accessory_models(title)):
            return False
    if (is_accessory(query) and not is_accessory(title) and ACCESSORY.search(title)
            and not ('фильтр' in required and 'фильтр' in words)):
        return False
    if required & BRANDS.keys() and not required & {'копия', 'реплика', 'муляж', 'макет', 'copy'}:
        if words & {'копия', 'реплика', 'муляж', 'макет', 'copy'} or 'мог бы быть' in title:
            return False
        if 'аналог' not in required and 'как оригинал' not in query:
            if 'как оригинал' in title or ('аналог' in words and not (
                    set(terms(title.partition('аналог')[2])) & BRANDS.keys() - required)):
                return False
    if 'iphone' in required and not required & PHONE_SUPPLIES and words & PHONE_SUPPLIES:
        if not re.search(r'\biphone\s*\d+.*(?:\+|\bс\b)', title):
            return False
    if 'iphone' in required and not requests_accessory(query):
        # The device can be the subject of a book or a connection target.
        related = {'радиомикрофон', 'микрофонная', 'микрофон', 'радиосистема', 'коврик', 'книга'}
        if words & related and not required & related:
            return False
        if ('глазами хак' in title or re.search(r'\bбез страха\b|\bдля начинающих\b', title)) and not required & {'глазами', 'книга'}:
            return False
    if required == {'кран'} and 'экран' in words and 'кран' not in words:
        return False
    if required == {'игра'} and 'игра' not in words and re.search(r'\b(?:лас играс|играй с умом)\b', title):
        return False
    if required == {'игра'} and re.search(
            r'(?:^|[.:]\s*)(?:(?:игровое|составное) поле|(?:основная )?книга ведущего|'
            r'ширма ведущего|набор миниатюр)\b', title):
        return False
    if re.match(r'(?:журнал|альманах)\b', title) and not required & {'журнал', 'альманах'}:
        return False
    if 'язык' in title and ',' in title:
        # A series listed among examples in a language guide is not its subject.
        subject = re.split(r'\b(?:на примерах?|на примере|по языку)\b', title, maxsplit=1)
        if len(subject) == 2 and ',' in subject[1] and not required.intersection(normalized_terms(subject[0])):
            return False
    if required == {'ручка'} and re.match(r'(?:подарочный )?(?:ежедневник|блокнот|планер)\b.*(?:\+|\()\s*ручка\b', title):
        return False
    if 'степлер' in required and not query.startswith(('скоб', 'анти')):
        if re.match(r'(?:анти[- ]?степлер|скоб\s*ы для (?:степлер|скобосшивател))', title):
            return False
    if required == {'ручка'} and re.match(r'(?:ножницы|папка|сковорода)\b', title):
        return False
    if required == {'бумага'} and re.match(r'(?:держатель|бланк|благодарность|грамота|диплом)\b', title):
        return False
    if required == {'гитара'} and re.match(r'(?:нотный |учебный )+сборник\b', title):
        return False
    if required == {'пазл'} and re.search(r'\bковрик-пазл\b', title):
        return False
    if required == {'коляска'} and re.search(r'\bматрасик\b.*\bв\b.*\bколяску\b', title):
        return False
    if required == {'кресло'} and title.startswith('диван ') and 'кресло' not in words:
        return False
    if 'насос' in required and 'ремкомплект' not in required and 'ремкомплект' in words:
        return False
    if not required & {'аренда', 'прокат', 'аренду'} and re.search(
            r'^(?:аренда|прокат)\b|\((?:аренда|прокат)\)|\bв аренду\b', title):
        return False
    service = required & {'замена', 'ремонт'}
    if service and 'iphone' in required and not accessory_models(query).issubset(accessory_models(title)):
        return False
    if title.startswith('пружина для ') and 'пружина' not in required:
        return False
    if not service and title.startswith('ремонт '):
        return False
    if not service and re.search(
            r'\b(?:замена (?:дисплея|дисплейного модуля|стекла|экрана)|ремонт (?:смартфона|телефона))\b', title):
        return False
    if ('замена дисплейного модуля' in query and 'замена стекла' in title
            and not re.search(r'замена (?:стекла\s*[,/]\s*)?дисплейного модуля', title)):
        return False
    # A finish search can cover both boards and their matching skirting.
    finish = required <= {'дуб', 'ясень', 'сосна', 'орех', 'бук'} and 'плинтус' in words
    if len(required) == 1 and query in BRANDS and re.match(r'^аккумулятор [a-z]+ ', title):
        if title.split()[1] != query and not title.startswith('аккумулятор для '):
            return False
    if title.startswith('фильтр ') and cartridge_reference(query, title):
        return True
    if query.isdigit() and re.search(rf'\b[a-z]*{query}\.\d+\.\d+\b', title):
        return True
    if is_accessory(title) and not requests_accessory(query) and not service and not finish:
        if not cartridge_reference(query, title) and (
                len(required) != 1 or not query.isascii() or not query.isalpha() or not branded_part(query, title)):
            return False
    # A comparison with a competing brand is not a match for that brand.
    comparison = re.split(r'\b(?:аналог|совместим\w* с)\b', title, maxsplit=1)
    if (len(comparison) == 2 and not requests_accessory(query) and not required & PHONE_SUPPLIES
            and not re.search(r'\b(?:аналог|совместим\w*)\b', query)):
        if (required & BRANDS.keys() & set(terms(comparison[1]))) - set(terms(comparison[0])):
            return False
    if 'бумага' in words and 'принтера' in required and 'бумага для принтера' in title:
        if required & {'a0', 'a1', 'a2', 'a3', 'a4', 'a5', 'a6'}:
            return True
    parts = COMPATIBILITY.split(title, maxsplit=1)
    if len(parts) == 2:
        # A purpose can precede the maker and SKU, but a room name alone
        # must not retrieve every product intended for that room.
        tail = parts[1].split()
        if (tail and tail[0] in {'кухни', 'кошек', 'собак', 'котят', 'щенков'}
                and required - {tail[0]} and not is_accessory(title)):
            parts = [title]
    if len(parts) == 2:
        # A platform in parentheses can follow an English game title.
        platform = re.search(r'\((ps[345]|xbox|nintendo switch)\)$', title)
        if len(required) == 1 and query.isascii() and query.isalpha() and branded_part(query, title):
            return True
        if (not required.intersection(terms(parts[0])) and required.issubset(terms(parts[1]))
                and not (platform and ' for ' in title and required == set(terms(platform[1])))):
            return False
    if 'книга' in required and 'конструктор' in words and 'конструктор' not in required:
        return False
    if 'кукла' in required and re.search(r'\b(?:книга|энциклопедия|история)\b', title):
        return False
    if 'конструктор' in required and 'поле' not in required and re.search(
            r'\b(?:поле игровое|игровое поле)\s*\(1pcs\b', title):
        return False
    if 'смеситель' in required and 'набор для ремонта' in title:
        return False
    if 'столешница' in required and not required & {'шкаф', 'стол', 'тумба', 'кухня'}:
        if re.search(r'\b(?:шкаф|стол|тумба|кухня)\b.*\+\s*столешница\b', title):
            return False
    if required & {'адаптер', 'adapter'} and not required & {'камера', 'фотоаппарат', 'kit', 'body'}:
        if re.match(r'^(?:фотоаппарат|камера)\b.*\b(?:адаптер|adapter)\b', title):
            return False
    if 'цемент' in required and 'штукатурка' not in required and re.search(
            r'\b(?:кухня|гарнитур|тумба|стенка|фуга|стол|шкаф|плитка|герметик|затирка|клей|штукатурка|очиститель|удалитель)\b',
            title):
        # A copied compound description ("цемент.фасад.") specifies the mix.
        if not ('штукатурка' in words and re.search(r'\bцемент\.[а-я]{3,}', query) and query in title):
            return False
    if 'ssd' in required and re.search(r'\b(?:ноутбук|компьютер|моноблок)\b', title):
        if not re.search(r'\b(?:ноутбук|компьютер|моноблок)\b', query):
            return False
    return True


# Only expand subject/grade equivalents for fuzzy matching, not literal phrases.
SCHOOL_TERMS = {
    'сшытак': 'тетрадь', 'лабараторных': 'лабораторных', 'практычных': 'практических',
    'біялогіі': 'биология', 'біялогія': 'биология', 'биологии': 'биология',
    'матэматыцы': 'математика', 'матэматыка': 'математика', 'математике': 'математика',
    'геаграфіі': 'география', 'геаграфія': 'география', 'географии': 'география',
    'фізіцы': 'физика', 'фізіка': 'физика', 'физике': 'физика',
    'хіміі': 'химия', 'хімія': 'химия', 'химии': 'химия',
    'класа': 'класс', 'клас': 'класс', 'класса': 'класс',
}


INFLECTIONS = {
    'лица': 'лицо', 'стрижки': 'стрижка', 'йоги': 'йога', 'кабель': 'кабели', 'кабели': 'кабель',
    'настольная': 'настольные', 'слуховой': 'слуховые', 'аппарат': 'аппараты',
}


UNIT_CATEGORIES = {'глобус', 'набор', 'папка', 'объектив', 'рюкзак', 'подгузники', 'бумага'}
UNIT_SUFFIXES = {unit for unit, scale in UNITS.values()}
INFLECTION_QUERIES = frozenset(INFLECTIONS.values())


# Compare foreign names only across scripts and only with another matched term.
# Do not submit a guessed spelling to a store or merge model numbers.
FOREIGN_NAMES = {
    'leica': 'лейка', 'fenix': 'феникс', 'shure': 'шур', 'jbl': 'джибиэль',
    'deuter': 'дойтер', 'luminarc': 'люминарк', 'ceresit': 'церезит',
    'echo': 'эхо', 'contour': 'контур', 'jasmine': 'жасмин',
}
SOUNDS = (('ight', 'айт'), ('oo', 'у'), ('ou', 'ау'), ('sh', 'ш'), ('ch', 'ч'),
          ('ph', 'ф'), ('ck', 'к'), ('th', 'т'), ('qu', 'кв'))
LATIN = str.maketrans('abcdefghijklmnopqrstuvwxyz','абкдефгхижклмнопкрстуввхиз')


@lru_cache(maxsize=4096)
def reading(token):
    if token in FOREIGN_NAMES:
        return FOREIGN_NAMES[token]
    for spelling, sound in SOUNDS:
        token = token.replace(spelling, sound)
    return token.translate(LATIN)


def _available_terms(required, words, title, category, extra):
    available = set(words)
    available.update(extra)
    if (required == {'iphone'} and 'iphone' not in available and 'смартфон' in words
            and available & BRANDS.keys() == {'apple'}
            and not available & {'watch', 'green', 'аналог', 'android', 'андроид'}
            and re.match(r'^(?:восстановленный )?(?:apple смартфон|смартфон apple)\b', title)):
        # Some catalogues put the manufacturer and product type in place of
        # the family. This does not confirm a model or any of its attributes.
        available.add('iphone')
    if available & {'класс', 'клас', 'класа', 'класса', 'сшытак', 'тетрадь'}:
        available.update(SCHOOL_TERMS[w] for w in words if w in SCHOOL_TERMS)
    if not required.isdisjoint(INFLECTION_QUERIES):
        available.update(INFLECTIONS[w] for w in words if w in INFLECTIONS)
    if 'зарядка' in required and 'зарядное устройство' in title:
        available.add('зарядка')
    if 'сменные' in required and re.match(r'^(?:оригинал )?насадки для\b', title):
        available.add('сменные')
    if 'фанатов' in words or 'поклонников' in words:
        # Restrict case recovery to the name after the audience marker.
        for word in normalized_terms(re.split(r'\b(?:фанатов|поклонников)\b', title)[-1]):
            if len(word) >= 4 and word.endswith('а'):
                available.add(word[:-1])
            if len(word) >= 4 and word.endswith(('ки', 'ги')):
                available.add(word[:-1] + 'а')
    if len(required) > 1 and ('-' in title or not available.isdisjoint(UNIT_CATEGORIES)):
        # Omitted units are meaningful only in their own product category.
        if 'рюкзак' in words:
            available.update(w[:-5] for w in words if w.endswith('000ml') and w[:-5].isdigit())
        if 'подгузники' in words or 'набор' in words:
            available.update(w[:-3] for w in words if w.endswith('pcs') and w[:-3].isdigit())
        if 'объектив' in words:
            available.update(re.findall(r'\b\d+-(\d+)mm\b', title))
        if 'папка' in words or 'объектив' in words or 'глобус' in words:
            for length in re.findall(r'(?<![\w.\-])([0-9]+)mm\b', title):
                if not re.search(rf'\b{length}-\d', title):
                    available.add(length)
        if 'бумага' in words:
            available.update(re.findall(r'\b(\d+)g/[мm][2²]\b', title))
        if '-' in title and any(w[0].isdigit() and w[-1].isalpha() for w in required):
            for number, suffix in re.findall(r'\b[a-z]+-(\d{2,})([a-z]{1,4})(?![\w-])', title):
                if suffix not in UNIT_SUFFIXES:
                    available.add(number + suffix)
    # Subtypes imply their parent, never the reverse.
    if available & {'пусеты', 'пуссеты', 'сережки'}:
        available.add('серьги')
    if 'ночник' in words:
        available.add('лампа')
    if 'бумага' in required and re.search(r'^(?:блок самоклеящийся|стикеры? .*\d+ лист|рулон для принтера)', title):
        available.add('бумага')
    if 'сказки' in required and 'сказки' in words and ' — ' in title:
        author = title.rsplit(' — ', 1)[1].split()
        if len(author) == 3 and author[-1] in required and all(w.isalpha() for w in author):
            available.update(w[0] for w in author[:2])
    if 'печатка' in words and not available & {'печать', 'штамп'}:
        available.add('кольцо')
    if available & {'фотобумага', 'термобумага'}:
        available.add('бумага')
    if 'аудиокабель' in words or 'патч-корд' in title:
        available.add('кабель')
    if 'экоплитка' in words:
        available.add('плитка')
    if 'столик' in words and not available & {'диван', 'кресло', 'кровать', 'коляска', 'шкаф', 'комод', 'ванночка'}:
        available.add('стол')
    if 'alpha' in required and {'sony', 'фотоаппарат'} <= available and re.search(r'\ba\d+[a-z]*\b', title):
        available.add('alpha')
    if 'электрогитара' in available:
        available.add('гитара')
    if 'софа' in words or 'тахта' in words:
        available.add('диван')
    if 'скобосшиватель' in words:
        available.add('степлер')
    if 'ручек' in words or 'ручками' in words:
        available.add('ручка')
    if 'кровать' in words and re.search(r'\bподъем\w*\.?\s*мех(?:анизм\w*)?\b', title):
        available.update(('под', 'мех'))
    if len(required) == 1 and next(iter(required)).isdigit():
        # A dotted spare-part catalogue reference has multiple segments.
        # A decimal price or dimension must remain indivisible.
        available.update(re.findall(r'\b[a-z]*(\d{3,})\.\d+\.\d+\b', title))
    if 'фильтры' in words:
        available.add('фильтр')
    if 'samsung' in required and 'galaxy' in words and not words & BRANDS.keys() and not requests_accessory(title):
        if re.match(r'^galaxy (?:[asm]\d{2}|z (?:fold|flip) ?\d+) (?:global |ultra )?\d+ \d+', title):
            available.add('samsung')
        if re.search(r'\b(?:[cс]мартфон|планшет) (?:андроид |sаmsung )?galaxy (?:[asm]\d{2}(?:fe)?|z (?:fold|flip) ?\d+|tab [as]\d+)\b', title):
            available.add('samsung')
    if required == {'yamaha', 'a', 's'} and re.search(r'\byamaha a-s\d{3,4}\b', title):
        available.add('s')
    if {'пушкин', 'сказки', 'а', 'с'} <= required and available & {'пушкин', 'пушкина'}:
        if 'сказки' in words and ('александр' in words or 'а' in words):
            available.update({'а', 'с'})
    if 'подушек' in words:
        available.add('подушка')
    if 'варочная' in words and 'поверхность' in words:
        available.add('панель')
    if 'варочная' in words and 'панель' in words:
        available.add('поверхность')
    if 'встроенная' in words:
        available.add('встраиваемая')
    if 'заборный' in words and 'блок' in words:
        available.add('забор')
    if 'полироль' in required and 'средство для полировки' in title:
        available.add('полироль')
    if 'игровой набор' in title:
        available.add('игра')
    if 'акустическая система' in title or 'аудиосистема' in words:
        available.add('акустика')
    if 'посудомойки' in words:
        available.add('посудомоечной')
    if 'ортопед' in words and 'кровать' in words:
        available.update({'ортопедом', 'с'})
    if 'кольцо' in words:
        for stem in ('бриллиант', 'сапфир', 'изумруд'):
            if any(w in words for w in (stem, stem + 'ом', stem + 'ами', stem + 'ов')):
                available.update((stem, stem + 'ом', stem + 'ами', stem + 'ов'))
    if 'пазлов' in words:
        available.add('пазл')
    if category == 'Диван' and 'кресло' in words and 'диван' not in words:
        category = ''
    if category and ',' not in category and ' и ' not in category.lower():
        available.update(terms(category))
    if category == 'Наушники и гарнитуры':
        available.add('наушники')
    if category == 'Умные часы и браслеты' and 'браслет' not in words:
        available.add('часы')
    if 'samsung' in available and 'galaxy' not in available and any(map(GALAXY_CODE.fullmatch, words)):
        available.add('galaxy')
    if 'краска' in words and 'интерьерная' in words:
        available.add('стен')
    for w in words:
        if 4 <= len(w) <= 7 and w.endswith(('gb', 'tb')) and w[:-2].isdecimal() and int(w[:-2]) >= 32:
            available.add(w[:-2])
            if 'ssd' in words and w.endswith('gb'):
                for base in (1000, 1024):
                    if int(w[:-2]) % base == 0:
                        available.add(str(int(w[:-2]) // base) + 'tb')
        if w.endswith('+'):
            available.add(w.rstrip('+'))
        if w.count('×') == 2:
            available.add(w.rsplit('×', 1)[0])
    # A truncated product query may end immediately before the unit.
    if any(w.endswith('v') and w[:-1].isdigit() for w in required):
        available.update(re.findall(r'\b\d+v/(\d+)hz\b', title))
    if 'матрас' in required:
        available.update(w.split('×')[0] for w in words if '×' in w)
    if 'цемент' in required or 'забор' in required:
        for value, unit in re.findall(r'\b(\d+)(g|mm)\b', title):
            if (unit == 'g' and 'цемент' in required) or (unit == 'mm' and 'забор' in required):
                available.add(str(int(value) / 1000).removesuffix('.0'))
    if required & {'телевизор', 'монитор'} or (
            available & {'телевизор', 'монитор'} and any(w.isdigit() and len(w) == 2 for w in required)):
        # Diagonal is often only given at the start of the model (55UT..., not 32S55).
        if not re.search(r'\b\d+inch\b', title):
            for word in words:
                if match := re.fullmatch(r'[a-z]?(\d{2})[a-z]\w+', word):
                    available.add(match[1])
    return available


def word_score(word, candidate):
    # Jaro-Winkler tolerates one dropped or transposed character. Require
    # substantial overlap first, so a common prefix cannot dominate.
    ratio = fuzz.ratio(word, candidate)
    if ratio >= 74 and OSA.distance(word, candidate, score_cutoff=1) == 1:
        if (candidate in BRANDS and len(candidate) == len(word) + 1 and len(word) >= 4
                and candidate[0] == word[0] and candidate[-1] == word[-1]):
            return max(90, 100 * JaroWinkler.normalized_similarity(word, candidate))
        return 100 * JaroWinkler.normalized_similarity(word, candidate)
    return ratio


@lru_cache(maxsize=8192)
def search_text(text):
    if '\u0301' in text:
        text = text.replace('\u0301', '')
    if '&' in text:
        text = unescape(text)
    if ' на ' in text:
        text = re.sub(r'(?<=\d) на (?=\d{2,4}\b)', '×', text)
    if ('л' in text or 'Л' in text) and 'литр' in text.casefold():
        text = re.sub(r'(?<=\d)\s*литр(?:а|ов)?\b', 'л', text, flags=re.I)
    return normalize_title(text)


def title_matches(query, title, fuzzy=True, inaccuracy=10, *, category='', extra=()):
    q, t = search_text(query_spelling(query) if fuzzy else query), search_text(title)
    if (category and re.fullmatch(r'(?:(?:приставка|консоль|игровая приставка) )?ps[345]', q)
            and re.match(r'(?:игры|аксессуары)\b', category, re.I)):
        return False
    if 'манжет' in q and 'манжет' in t:
        # A bare cuff range is in cm. Keep the two endpoints bound together.
        def cuff_range(text):
            return re.sub(r'\b(\d{2})\s*[-–—]\s*(\d{2})(?:0mm)?\b', r'\1to\2cm', text)
        q, t = cuff_range(q), cuff_range(t)
    if fuzzy:
        q, t = search_spelling(q), search_spelling(t)
    required, words = normalized_terms(q), normalized_terms(t)
    if not required or not words:
        return False
    if not fuzzy:
        n = len(required)
        return compatible(q, t) and any(words[i:i + n] == required for i in range(len(words) - n + 1))

    required = set(required) - {'для', 'и', 'for'}
    if not required:
        return False
    if required.issubset(words):
        return compatible(q, t)
    available = _available_terms(required, words, t, category, extra)
    missing = required - available
    # Join only adjacent model fragments, keeping the complete suffix.
    if missing and any(w.isdigit() for w in words) and any(
            w.isascii() and w[0].isalpha() and NUMBER.search(w) for w in missing):
        for prefix, number, suffix in re.findall(r'\b([a-z]{2,4}) (\d{2,5})(?: (xtx?|ti))?\b', t):
            if prefix not in UNIT_SUFFIXES:
                missing.discard(prefix + number + suffix)
    if not missing:
        return compatible(q, t)
    # Compare each missing word only to unused words. A long common brand
    # cannot compensate for a wrong model number or a missing specification.
    if not query.isascii() and not required.isdisjoint(available):
        used = set()
        for word in tuple(missing):
            if len(word) >= 3 and re.fullmatch('[а-я]+[0-9]*', word):
                candidates = [w for w in available - required if w.isascii() and (len(w) >= 4 or w in FOREIGN_NAMES) and reading(w) == word]
                if len(candidates) == 1:
                    used.add(candidates[0])
                    missing.remove(word)
        if used:
            if (available - required) & {'копия', 'реплика', 'муляж', 'макет', 'copy'}:
                return False
            available.difference_update(used)
        if not missing:
            return compatible(q, t)
    if not inaccuracy or any(NUMBER.search(w) or w in PROTECTED or w in BRANDS or len(w) < 4 or w in COLORS.values()
                             for w in missing):
        return False
    pool = {w for w in available - required if w.isalpha() and len(w) >= 4}
    surnames = {name + 'а': name for name in AUTHOR_GENITIVE.findall(t)}
    corrections = {}
    loss = 0
    for word in sorted(missing):
        if not pool:
            return False
        # A misspelt synonym (телефно) still needs its original spelling
        # (телефон) for comparison after the title became смартфон.
        score, hit = max((word_score(word, spelling), candidate) for candidate in pool
                         for spelling in (candidate, *SPELLINGS.get(candidate, ()),
                                          *((surnames[candidate],) if candidate in surnames else ()))
                         if spelling == candidate or OSA.distance(word, spelling, score_cutoff=1) <= 1)
        if score < 75 or (hit.startswith(word) and len(hit) > len(word) + 1):
            return False
        # A final capital after lowercase letters can identify a model
        # edition. Inspect the store spelling before case folding.
        if (hit.isascii() and word[:-1] == hit[:-1] and word[-1] != hit[-1]
                and any(m[0].lower() == hit for m in re.finditer(r'\b[A-Za-z]+[a-z][A-Z]\b', title))):
            return False
        loss += (100 - score) * len(word)
        corrections[word] = hit
        pool.remove(hit)
    if loss > inaccuracy * sum(map(len, required)):
        return False
    # Recheck the intended item after correcting a typo, including accessories.
    corrected = ' '.join(corrections.get(w, w) for w in normalized_terms(q))
    if requests_accessory(corrected) and not requests_accessory(q):
        return compatible(corrected, t)
    return compatible(q, t) and compatible(corrected, t)
