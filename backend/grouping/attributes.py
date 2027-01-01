import re

from .identifiers import verified_ids
from .conditions import CATALOG_CONDITION
from .search import is_accessory
from .models import OfferInput, ProductProfile
from .normalize import BRANDS, COLORS, normalize_title


TYPES = (
    ('ram_module', r'оперативная память'),
    ('display', r'монитор|информационная панель|проектор'),
    ('peripheral', r'беспроводное зарядное устройство|переходник/адаптер'),
    ('tablet', r'планшет'),
    ('computer', r'ноутбук\w*|thinkpad|видеокарт\w*|процессор\w*|ssd|rtx|laptop|macbook|компьютер\w*'),
    ('lens', r'объектив\w*|lens'),
    ('photo', r'фотоаппарат\w*|eos|камера|kit|body'),
    ('audio', r'sony (?:wh|wf)-\w+|саундбар|galaxy buds|наушник\w*|headphones|колонк\w*|гитар\w*|синтезатор\w*'),
    ('watch', r'час[ыа]|watch|браслет\w*'),
    ('phone', r'смартфон|iphone|nothing phone|galaxy [aszm]\d+\w*|pixel \d+\w*|redmi note'),
    ('appliance', r'холодильник\w*|духов\w* шкафы?|стиральн\w*|телевизор\w*|пылесос\w*|кофемашин\w*|вытяжк\w*'),
    ('building', r'кабель|провод|цемент|плитк\w*|ламинат|смесь|краск\w*|грунтовк\w*'),
    ('furniture', r'диван\w*|матрас\w*|шкаф\w*|стол[ы]?|стул|кровать|кресло|комод'),
    ('decor', r'ваза|светильник\w*|декор\w*|ковер|зеркало'),
    ('books', r'книг\w*|isbn|учебник\w*'),
    ('toys', r'lego|конструктор\w*|игрушк\w*'),
    ('games', r'манчкин|каркассон|игр[аы]|playstation|xbox'),
    ('jewelry', r'кольц\w*|серьг\w*|подвеск\w*'),
    ('medical', r'тонометр\w*|ингалятор\w*|глюкометр\w*'),
)
TYPE_PATTERN = re.compile('|'.join(fr'(?P<{k}>\b(?:{v})\b)' for k, v in TYPES))
MEMORY = re.compile(r'\b(\d{1,3})(?:gb)?/(\d{1,4})(gb|tb)?\b')
MEASURES = re.compile(r'(?<![\w.])(\d+(?:\.\d+)?)(inch|hz|pcs|ml|mm|w|v|g)\b')
FIELD = dict(inch='diagonal', hz='frequency', pcs='pack_count', ml='volume',
             mm='length', w='power', v='voltage', g='mass')
SIZE = re.compile(r'\b\d+(?:\.\d+)?(?:×\d+(?:\.\d+)?){1,2}(?:mm|см|cm|м|m)?\b')
MODEL = re.compile(r'(?=.*[a-zа-я])(?=.*\d)[\w.+-]+$')
EDITION = {'lite', 'pro', 'max', 'ultra', 'plus', 'mini', 'fe', 'se', 'air', 'ti', 'super'}
MATERIALS = {'сталь', 'дуб', 'пластик', 'кожа', 'ткань', 'дерево', 'сосна', 'мдф'}
CONDITION = re.compile(r'\b(б[/\\]у|бу|used|refurbished|копия|реплика|муляж|макет|уцен\w*|во[сc][сc]тановлен\w*|витринн\w*)\b')
GENERIC = {'смартфон', 'мобильный', 'купить', 'магазин', 'товар'}
TOKEN = re.compile(r'[\w]+(?:[./×-][\w]+)*\+*|\+')
CAPACITY = re.compile(r'(?<![\w.])(\d+(?:\.\d+)?)(gb|tb)\b')
DRIVE_CODE = re.compile(r'\bmz(?:-[a-z0-9]{8,12}|[a-z0-9]{8,13}-[a-z0-9]{5})\b')
MODULE_CODE = re.compile(r'\bm\d{3}[a-z0-9]{7,10}-[a-z0-9]{3,5}\b')
EOS_BODY = re.compile(r'\beos r(?:p|\d{1,3})?(?: mark [ivx]+)?\b')
ZOOM_KIT = re.compile(
    r'\bkit (rf|rf-s|ef|ef-s) (\d{1,3}-\d{1,3})(?:mm)? f/?(\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)?)\b')
# Manufacturer's short names for the same full regional code. Do not
# extrapolate to another suffix, resolution, finish or package.
SERIES_LABELS = {
    'ls27d604uaixci': 's60ud', 'ls32d604uaixci': 's60ud',
    'ls27d700eaixci': 's70d', 'ls27d804uaixci': 's80ud',
    'ls24f330eaixci': 'essential s3', 'vcc8874h35/xev': 'rambo sc88',
}


def catalog_title(text):
    """Restore redundant type names only for unambiguous factory part numbers."""
    if 'samsung' not in text:
        return text
    if CAPACITY.search(text) and not re.search(r'\b(?:ноутбук|компьютер|сервер|чехол|для)\b', text):
        if DRIVE_CODE.search(text):
            text = re.sub(r'\b(?:жесткий диск|накопитель|диск) ssd\b|\bssd диск\b', 'ssd', text)
            if not re.search(r'\bssd\b', text):
                text = 'ssd ' + text
        elif 'ddr' in text and MODULE_CODE.search(text) and 'оперативная память' not in text:
            text = 'оперативная память ' + text
    if re.fullmatch(r'samsung qm\d{2}[a-z] \(?lh\d{2}[a-z0-9]{10}\)?', text):
        text = 'информационная панель ' + text
    return text


def detect_kind(text):
    # A model mentioned after "for" describes compatibility, not the product.
    if is_accessory(text):
        return 'accessory'
    match = TYPE_PATTERN.search(text)
    return match.lastgroup if match else 'unknown'


def build_profile(offer: OfferInput) -> ProductProfile:
    facts = offer.facts or {}
    text = catalog_title(normalize_title(offer.title))
    text = text.replace('адаптер/переходник', 'переходник/адаптер')
    kind = detect_kind(text)
    if kind == 'photo' and 'kit' in text:
        # A mount plus zoom range followed by an aperture identifies the
        # focal length notation. Do not supply a mount or an aperture.
        text = ZOOM_KIT.sub(r'kit \1 \2mm f/\3', text)
    category = detect_kind(normalize_title(str(facts['category']))) if facts.get('category') else 'unknown'
    # A spare-parts department covers many different kinds of component.
    if facts.get("catalog_role") == "part" and category == "accessory" and kind == "unknown":
        category = "unknown"
    if kind == 'unknown':
        kind = category
    if kind in ('phone', 'computer', 'tablet'):
        if '+' in text:
            text = re.sub(r'\b(\d{1,3})(?:gb)?\s*\+\s*(\d{2,4})(gb|tb)\b', r'\1/\2\3', text)
        if 'gb ' in text:
            text = re.sub(r'\b(\d{1,3})gb\s+(\d{2,4})(gb|tb)\b', r'\1/\2\3', text)
    fields, sources, conflicts = {}, {}, set()

    def put(key, value, source='title'):
        if not value:
            return
        if key in fields and fields[key] != value:
            conflicts.add(key)
        else:
            fields[key] = value
            sources[key] = source if key not in sources else 'both'

    if category != 'unknown' and category != kind and kind != 'accessory':
        conflicts.add('category')
    if re.search(r'\b(?:рассрочк\w*|в кредит|с картой|по карте|по подписке)\b', normalize_title(offer.title)):
        put('price_kind', 'conditional')
    if ('заказ' in text or 'отгру' in text) and re.search(r'\b(?:отгружаем|отгрузка|мин\.? заказ|минимальный заказ) (?:не менее |от )?\d+', text):
        put('price_kind', 'conditional')
    if 'заказ' in text and re.search(r'\b(?:под\s+заказ|предзаказ)\b', text):
        put('price_kind', 'on_order')
    if 'обмен' in text and re.search(r'\b(?:только обмен|при обмене)\b|\([^)]*\bобмен\b[. ]*\)', text):
        put('condition', 'exchange')
    if kind == 'appliance' and 'red solution' in text:
        put('brand', 'red solution')
    if kind == 'appliance':
        # Only the number immediately following the series label is descriptive.
        series = re.search(r'\b(?:serie|серия)\s+(\d+)\b', text)
        if series:
            put('appliance_series', series[1])
    words = TOKEN.findall(text)
    for word in words:
        if word in BRANDS and kind != 'accessory':
            put('brand', BRANDS[word])
        if word in COLORS and not (word == 'звездный' and 'звездный белый' in text):
            put('color', COLORS[word])
        if word in MATERIALS:
            put('material', word)
        if kind == 'computer' and word in ('tray', 'oem', 'box'):
            put('packaging', word)
        if word in ('kit', 'body', 'комплект', 'набор'):
            put('bundle', word)
        if word in ('esim', 'dual-sim', 'sim', 'dualsim'):
            put('sim', 'sim+esim' if 'esim' in words and 'sim' in words else word)
        if word in ('eu', 'ru', 'global', 'cn', 'us', 'европа'):
            put('region', word)
    if kind == 'photo' and (lens := re.search(r'\b\d{1,3}-\d{1,3}mm\b', text)):
        put('lens', lens[0])
    if 'b-stock' in text and re.search(r'\bb-stock\b', text):
        put('condition', 'b-stock')
    if match := CONDITION.search(text):
        put('condition', match[1])
    if kind == 'phone' and re.search(r'\b(?:akb|акб|battery health)\s*:?\s*\d{1,2}\s*%', text):
        put('condition', 'used')
    if kind == 'books' and (isbn := re.search(r'\bisbn(?:-1[03])?[\s:]+([\d -]{9,23}[\dx])\b', text)):
        facts = {**facts, 'isbn': facts.get('isbn') or isbn[1]}
    if kind == 'computer' and (cpu := re.search(r'\b(?:i[3579]-\w+|ryzen \d \w+)\b', text)):
        put('cpu', cpu[0])
    if kind == 'toys' and 'lego' in words:
        words = [w for w in words if w != 'конструктор']
    if kind in ('furniture', 'decor') and (name := re.search(r'[«"]([^»"]+)[»"]', text)):
        put('collection', name[1])
    if unit := re.search(r'(?:\bза\s+|/)(м²|м2|пог\.?\s*м|м|шт|кг|упаковку)\b', text):
        put('sell_unit', unit[1])
    if kind == 'phone' and (network := re.search(r'\b([345]g)\b', text)):
        put('network', network[1])
    for match in MEASURES.finditer(text):
        if match[0] == fields.get('network'):
            continue
        if kind == 'peripheral' and match[2] == 'mm' and text[:match.start()].endswith('jack '):
            put('jack_diameter', match[1])
        else:
            put(FIELD[match[2]], match[1])
    if size := SIZE.search(text):
        put('dimensions', size[0])
    if kind == 'building' and not facts.get('sell_unit'):
        if 'mass' in fields and 'цемент' in words and 'sell_unit' not in fields:
            put('sell_unit', 'упаковка')
    if kind in ('phone', 'computer', 'tablet'):
        pairs = MEMORY.findall(text)
        # Desktop listings can name RAM and SSD separately. Do not assign
        # the first capacity to storage or drop a third disk as redundant.
        if kind == 'computer' and not pairs and len(CAPACITY.findall(text)) == 2:
            ram = re.search(r'\b(?:ddr[345]|озу|ram) (\d+)gb\b', text)
            drive = re.search(r'\b(?:ssd|hdd) (\d+)(gb|tb)\b', text)
            if ram and drive:
                put('ram', ram[1])
                put('storage', drive[1] + ('tb' if drive[2] == 'tb' else ''))
        if len(pairs) > 1 or len(set(CAPACITY.findall(text))) > (2 if pairs or 'ram' in fields else 1):
            conflicts.add('memory')
        if pair := MEMORY.search(text):
            put('ram', pair[1])
            put('storage', pair[2] + ('tb' if pair[3] == 'tb' else ''))
        elif 'storage' not in fields and (storage := CAPACITY.search(text)):
            put('storage', storage[1] + ('tb' if storage[2] == 'tb' else ''))
    if kind == 'phone':
        if re.search(r'[a-zа-я]/[a-zа-я]', text):
            shades = {COLORS[w] for w in re.findall(r'[\w-]+', text) if w in COLORS}
            if len(shades) > 1:
                put('variant_scope', 'multiple')
        if 'iphone' in words:
            for shade in ('природный титан', 'ночное небо', 'звездный белый'):
                if shade in text and 'color' not in fields:
                    put('color', shade)
        edition = ' '.join(w for w in words if w in EDITION)
        put('edition', edition or 'base')
        for series in ('iphone', 'galaxy', 'phone', 'pixel', 'redmi', 'poco', 'honor', 'xiaomi'):
            if series in words:
                put('series', series)
                break
    if kind == 'photo' and 'canon' in words and (body := EOS_BODY.search(text)):
        put('model', body[0])
        # The EOS R system is mirrorless. Keep the generation, lens,
        # focus motor and any extras in the exact comparison.
        words = [w for w in words if w != 'беззеркальный']
    elif kind == 'toys' and 'lego' in words:
        put('model', next((w for w in words if w.isdigit() and 4 <= len(w) <= 6), None))
    elif kind == 'audio' and (buds := re.search(r'\bgalaxy buds (\d+|core|fe)(?: (pro|fe|plus))?\b', text)):
        put('model', buds[0])
    elif kind == 'phone' and (named := re.search(r'\biphone (air|duo)\b', text)):
        put('model', named[0])
    elif kind == 'ram_module':
        put('model', next((w for w in words if len(w) >= 10 and MODEL.fullmatch(w)
                           and not w.startswith(('pc', 'ddr'))), None))
        if capacity := re.search(r'\b(\d+)gb\b', text):
            put('storage', capacity[1])
    elif kind == 'peripheral':
        put('model', next((w for w in words if re.fullmatch(r'[a-z]{2,4}-[a-z0-9]{4,}', w)
                           and MODEL.fullmatch(w)), None))
    elif kind == 'computer' and 'ssd' in words and (code := DRIVE_CODE.search(text)):
        put('model', code[0])
    elif kind == 'appliance' and (code := re.search(r'\b[a-z]+\d+[a-z0-9]*/[a-z][a-z0-9]+\b', text)):
        # A family identifier can precede a full model/region pair.
        put('model', code[0])
    elif kind == 'display':
        # A family like Odyssey G5 is insufficient. Require a full SKU.
        min_length = 9 if 'монитор' in words else 5
        put('model', next((w for w in words if len(w) >= min_length and MODEL.fullmatch(w)
                           and not MEASURES.fullmatch(w)), None))
    else:
        for word in words:
            if word.isdigit() and kind == 'phone':
                put('model', word)
                break
            if kind == 'appliance' and re.fullmatch(r'[a-z]+\d+[a-z0-9]*/[a-z0-9]+', word):
                put('model', word)
                break
            if (MODEL.fullmatch(word) and not MEASURES.fullmatch(word)
                    and not word.endswith(('gb', 'tb')) and word not in ('4g', '5g')):
                put('model', word)
                break

    if not facts.get('condition') and 'condition' not in fields:
        put('condition', CATALOG_CONDITION.get(offer.shop), 'catalog')
    for key in ('brand', 'condition', 'sell_unit', 'pack_count', 'price_kind', 'variant_scope', 'catalog_role'):
        if facts.get(key) is not None:
            value = normalize_title(str(facts[key]))
            if key == 'brand':
                value = BRANDS.get(value, value)
            defaults = {'pack_count': '1', 'price_kind': 'exact', 'condition': 'new', 'variant_scope': 'exact'}
            if key in fields or value != defaults.get(key):
                put(key, value, 'feed')
    for key, raw in (facts.get('attributes') or {}).items():
        if isinstance(raw, (str, int, float)):
            value = normalize_title(str(raw))
            if key in ('ram', 'storage'):
                value = value.removesuffix('gb')
            if key == 'color':
                value = COLORS.get(value, value)
            put(key, value, 'feed')

    if kind == 'furniture' and 'матрас' in words and 'brand' in fields:
        collection = [w for w in words if w not in BRANDS and w not in COLORS
                      and w not in ('матрас', 'беспружинный', 'пружинный') and w.isalpha()]
        if collection:
            put('collection', ' '.join(collection))
    ids = verified_ids(facts)
    if len({k for k, _ in ids}) < len(ids):
        conflicts.add('identifier')
    # Preserve unclassified words: a suffix may be the only sign of a different version.
    if kind == 'appliance' and 'appliance_series' in fields:
        words = TOKEN.findall(re.sub(r'\b(?:serie|серия)\s+\d+\b', '', text))
    if kind == 'audio' and (facts.get('category') == 'Наушники и гарнитуры'
                            or re.search(r'\bsony (?:wh|wf)-\w+', text)):
        words.append('наушники')
    if fields.get('brand') == 'samsung' and (label := SERIES_LABELS.get(fields.get('model'))):
        words.extend(label.split())
    tokens = frozenset(COLORS.get(w, w) for w in words if w not in GENERIC
                       and not (kind in ('phone', 'computer', 'tablet') and MEMORY.fullmatch(w)))
    return ProductProfile(text, kind, fields, tokens, ids, frozenset(conflicts), sources)
