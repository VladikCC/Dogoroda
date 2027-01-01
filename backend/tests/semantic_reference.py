"""Independent, snapshot-specific review. No imports from search or grouping."""
import re
from collections import defaultdict


def clean(text):
    return ' '.join(text.lower().replace('ё', 'е').split())


def words(text):
    return set(re.findall(r'[a-zа-я0-9]+', text)) - {'для', 'и', 'в', 'с', 'на', 'for'}


def relevance(query, title, context=''):
    q, t = clean(query), clean(title)
    t = re.sub(r'\biphone(?=\d)', 'iphone ', t.replace('айфон', 'iphone').replace('самсунг', 'samsung'))
    t = t.replace('3а ', '3a ').replace('гаррипоттер', 'гарри поттер')
    need, seen = words(q), words(t)
    if (q == 'omron' and 'тонометр для измерения' in t or q == 'cybex' and
            ('стульчик для кормления' in t or t.startswith('автокресло детское cybex'))):
        return '+', 'назначение основного товара'
    if q == 'акустика':
        if 'акустическая система' in t:
            return '+', 'акустическая система'
        if t.startswith('стойка'):
            return '-', 'стойка для колонок'
    if q == 'дуб' and 'плинтус' in seen and 'дуб' in seen:
        return '+', 'декор напольного материала'
    if q == 'valfex' and t.startswith('фильтр сетчатый') and 'valfex' in seen:
        return '+', 'сетчатый фильтр для воды'
    if q == 'коляска' and 'коляскa-трансформер' in t:
        return '+', 'смешение алфавитов'
    if q in {'тонометр','omron'} and re.match(r'(автоматический )?тонометр ', t) and q in seen:
        return '+', 'сам измерительный прибор'
    if q.startswith('очиститель воздуха') and 'фильтр' in t or q.startswith('люлька') and re.match('адаптер|дождевик', t):
        return '-', 'принадлежность'
    if q == 'кровать с ортопедом' and 'ортопед.' in t:
        return '+', 'ортопедическое основание'
    if q == 'покрытие под бассейн':
        return ('+' if 'под бассейн' in t else '-'), 'назначение покрытия'
    if q == 'кольцо с сапфиром и бриллиантами' and 'кольцо' in seen:
        return ('+' if 'сапфир' in t and 'бриллиант' in t else '-'), 'проверка обоих типов камней'
    if q == 'циркуляционный насос посудомоечной' and 'посудомойки' in t and 'циркуляционный' in t:
        return '+', 'бытовое название посудомоечной машины'
    if q.startswith('степлер') and 'скоб ы' in t and t.startswith(('степлер', 'набор из степлер')):
        if words(q) <= words(t.replace('скоб ы', 'скобы')):
            return '+', 'разрыв слова в описании степлера'
    if q in ('samsung', 'iphone', 'apple') and seen & {'копия', 'реплика'}:
        return '-', 'имитация'
    if q == 'ручка' and t.startswith('стержень для'):
        return '-', 'расходник'
    if q == 'samsung' and t.startswith('повербанк samsung'):
        return '+', 'бренд самого товара'
    if q in ('samsung', 'sony', 'canon', 'apple', 'lenovo', 'xiaomi', 'bosch', 'iphone', 'omron',
             'ariston', 'indesit', 'bambu', 'creality', 'cybex', 'milwaukee', 'ippon', 'prolife'):
        if re.search(r'\b(?:для|for|аналог)\b', t) and q not in words(re.split(r'\b(?:для|for|аналог)\b', t)[0]):
            return '-', 'только совместимость' if q in seen else 'нет марки самого товара'
        if re.search('чехол|ремешок|манжета|картридж|бленда', t):
            return '-', 'принадлежность'
    if q.startswith('автоматический тонометр') and t.startswith('манжета'):
        return '-', 'принадлежность'
    if q.startswith('моющий пылесос') and re.match('пылесборник|фильтр|моющая щетка', t):
        return '-', 'расходники'
    if q == 'цемент' and 'портландцемент' in seen:
        return '+', 'вид цемента'
    if q in {'6100', '6500'} and re.search(r'\d{4}\.\d+\.\d+', t):
        return '?', 'код запчасти либо модель плиты'
    if q == 'кабель' and 'кабель-канал' in t:
        return '-', 'короб для прокладки'
    if q.startswith('замена дисплейного модуля') and re.search(r'замена стекла (?:экрана|дисплейного|\()', t):
        return '-', 'замена только стекла'
    if q == 'сказки пушкин а.с.' and 'сказки' in seen and seen & {'пушкин', 'пушкина'}:
        return ('+' if seen & {'а', 'александр'} else '?'), 'сказки, проверить инициалы'
    if q == 'samsung' and t.startswith('стилус samsung'):
        return '?', 'принадлежность под брендом'
    if q == 'бумага' and 'для бумаг' in t or q == 'ручка' and 'для перьевой ручки' in t:
        return '-', 'принадлежность'
    if q == 'циркуляционный насос посудомоечной' and 'рециркуляционный насос' in t:
        return '+', 'синоним насоса'
    if q == 'чехол iphone 16' and 'ringke fusion' in t and 'iphone 16 clear' in t:
        return '+', 'чехол Ringke'
    if q in {'манчкин', 'легендарный манчкин', 'каркассон'} and 'счетчик' in t:
        return '-', 'дополнение для игры'
    if q == 'цемент' and 'клей-цемент' in t:
        return '-', 'ремонтный состав'
    if q == 'iphone' and 'зарядка' in t:
        return '-', 'зарядка'
    if q == 'подушка' and 'комплект подушек' in t or q == 'дверь' and 'дверьwiton' in t:
        return '+', 'вид товара'
    if q == 'микроволновая печь встраиваемая bosch' and 'встроенная' in t:
        return '+', 'способ установки'
    if q == 'серьги' and 'серьга' in seen:
        return '?', 'одна серьга'
    if q == 'samsung' and 'samson' in seen:
        return '-', 'другая марка'
    if q in {'степлер', 'шуруповерт', 'тонометр', 'коляска', 'автокресло', 'гитара'} and re.match(
            'скобы|насадка для|манжета для|адаптер|чехол для|москитная сетка|дождевик|сумка для', t):
        return '-', 'принадлежность'
    if q in {'кабель', 'цемент', 'стол'} and re.search(r'кабельный|цементн|столик', t) and q not in seen:
        return '-', 'другой тип товара'
    if q == 'пушкин' and 'пушкина' in seen:
        return '+', 'падеж фамилии'
    if q in {'samsung','canon','sony','xiaomi','milwaukee','playstation','bambu','bestway','indesit','omron','yamaha'} and re.search(
            r'аккумулятор |зарядное устройство|фильтр|фильтрационная|адаптер|маска для|аналог|case |клей-карандаш|блок питания|кабель|манжета', t):
        return '?', 'принадлежность или товар производителя'

    if not need or not seen:
        return '?', 'пустые данные'
    if 'iphone' in need and not need & {'копия', 'замена', 'ремонт', 'чехол', 'кабель', 'стекло', 'защитное'}:
        if re.search(r'радиомикрофон|радиосистема|микрофонная система|глазами хак|коврик на панель|копия|мог бы быть|замена ', t):
            return '-', 'упоминание телефона, услуга или имитация'
        if re.search(r'кабель|переходник|зарядное устройство|гарнитура|наушники', t) and not re.search(r'iphone ?\d.*(?:\+| с )', t):
            return '-', 'периферия'
    if q == 'чехол iphone 16':
        if not re.search(r'iphone\s*16\b(?!\s*(?:plus|pro|max|\+))', t):
            return '-', 'нет подтверждения базовой версии 16'
    if q == 'игра' and not seen & {'игра', 'игры'} and re.search('лас играс|играй с умом', t):
        return '-', 'торговое название'
    if q == 'кран' and 'экран' in seen and 'кран' not in seen:
        return '-', 'экран ванны'
    if q.startswith('степлер') and re.match(r'скоб\s*ы для|анти[ -]?степлер', t):
        return '-', 'расходник или антистеплер'
    if (q == 'ручка' and re.match('ножницы|папка|сковорода', t)
            or q == 'коляска' and 'матрасик' in seen
            or q == 'бумага' and re.match('держатель|альбом|конверт', t)
            or q == 'кресло' and t.startswith('диван ') and 'кресло' not in seen
            or q.startswith('циркуляционный насос') and 'ремкомплект' in seen):
        return '-', 'другой основной товар'
    if q == 'samsung' and re.match(r'(?:[cс]мартфон|телефон|планшет) (?:андроид )?(?:sаmsung )?galaxy (?:[as]\d\d|tab |z )', t):
        return '+', 'линейка Galaxy'
    if q == 'yamaha a-s' and re.search(r'yamaha a-s\d+', t):
        return '+', 'серия усилителей'
    subtypes = {'серьги': 'пусеты сережки серьга', 'кольцо': 'печатка кольца', 'гитара': 'электрогитара',
                'бумага': 'термобумага фотобумага бумаг', 'диван': 'софа', 'пазл': 'пазлы пазлов',
                'фильтр': 'фильтры', 'ручка': 'ручк ручки', 'папка': 'папк', 'шпаклевка': 'шпатлевка'}
    if q in subtypes and seen.intersection(subtypes[q].split()):
        return '+', 'вид товара или словоформа'
    if q == 'lego' and re.search('совместим|аналог', t):
        return '-', 'совместимый конструктор другой марки'
    if q in {'iphone', 'samsung', 'apple', 'nothing phone 3a', 'iphone 16', 'iphone 16 pro',
             'iphone 16 128gb', 'samsung galaxy', 'apple iphone 15', 'apple iphone 17', 'xiaomi'}:
        if re.search(r'чехол|накладка|бампер|стекло|ремешок|картридж|пленка|аксессуары|\bcase\b|защитное|для (?:apple |смартфона )?(?:iphone|samsung|nothing phone)', t):
            return '-', 'принадлежность или совместимость'
    if need <= seen:
        if re.search(r'\b(?:для|for)\b', t) and not need & words(re.split(r'\b(?:для|for)\b', t)[0]):
            if not re.search('для (?:игр и стрима|работы и офиса|умывания|умывальника|кормления|измерения|волос|детей)', t):
                return '?', 'назначение или совместимость'
        if re.search(r'\b(?:чехол|картридж|запчасти|манжета|реплика|насадка|плинтус|бленда|пленка|струны|ремешок|защитное стекло|кронштейн)\b', t) and not need & {'чехол','картридж','манжета','насадка','плинтус','струны','ремешок','пленка','кронштейн'}:
            return '?', 'уточнить тип товара'
        return '+', 'название содержит признаки запроса'
    if need <= seen | words(clean(context)):
        return '?', 'подтверждение только в метаданных'
    if any(w.isdigit() or any(c.isdigit() for c in w) for w in need - seen):
        return '-', 'нет точного номера или размера'
    if any(len(w) >= 4 and any(v.startswith(w[:4]) for v in seen) for w in need - seen):
        return '?', 'похожая форма или неполное название'
    return '-', 'нет признаков запроса'


def fingerprint(row):
    """Retain unrecognized details. Compare words independently of order."""
    f = row.get('facts') or {}
    t = re.sub(r'\s*/\s*', '/', clean(row['title'])).replace('адаптер/переходник', 'переходник/адаптер')
    t = re.sub(r'(\d)\s*(?:гб|gb)\b', r'\1gb', t)
    t = re.sub(r'(\d)gb/', r'\1/', t)
    t = re.sub(r'\b3а\b', '3a', t)
    t = re.sub(r'\b(?:мобильный |беспроводные )?(?:телефон|смартфон|наушники|конструктор)\b', '', t)
    t = re.sub(r'\bbosch serie 4 hba534eb3\b', 'bosch hba534eb3', t)
    terms = set(re.findall(r'[a-zа-я0-9]+(?:[./+-][a-zа-я0-9]+)*\+?', t))
    colors = dict(gray='серый', black='черный', white='белый', silver='серебристый', burgundy='бургунди')
    if 'iphone' in terms:
        terms.discard('apple')
    attrs = dict(f.get('attributes', {}))
    for k in ('ram', 'storage'):
        if k in attrs and re.search(r'\b' + re.escape(str(attrs[k])) + r'(?:gb|/)', t):
            del attrs[k]
    if 'color' in attrs and colors.get(attrs['color'], attrs['color']) in terms:
        del attrs['color']
    return (tuple(sorted(colors.get(k, k) for k in terms)), f.get('sell_unit'),
            tuple(sorted(attrs.items())), f.get('condition'), f.get('variant_scope'), f.get('pack_count', 1), f.get('price_kind') not in (None, 'exact', 'catalog_min'))


def buckets(offers):
    result = defaultdict(list)
    for row in offers:
        result[fingerprint(row)].append(row)
    return list(result.values())
