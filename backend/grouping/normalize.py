import json
import re
import unicodedata
from decimal import Decimal
from functools import lru_cache
from pathlib import Path


def dictionary(name):
    return json.loads((Path(__file__).parent / "dictionaries" / (name + ".json")).read_text("utf-8"))


UNITS = dictionary("units")
COLORS = dictionary("colors")
BRANDS = dictionary("brands")
SYNONYMS = dictionary("synonyms")
MEASURE = re.compile(r'(?<![\w.×])(\d+(?:\.\d+)?)\s*(' + '|'.join(UNITS) + r')(?!\w)')
DIMENSION = re.compile(r'(?<=\d)\s*[хx×*]\s*(?=\d)')
WORD = re.compile(r'\b(?:' + '|'.join(map(re.escape, SYNONYMS)) + r')\b')


def measure(match):
    unit, scale = UNITS[match[2]]
    digits = match[1]
    if len(digits) <= 16 and digits.isdecimal():
        return str(int(digits) * scale) + unit
    value = format(Decimal(match[1]) * scale, 'f')
    return (value.rstrip('0').rstrip('.') if '.' in value else value) + unit


@lru_cache(maxsize=8192)
def normalize_title(title: str) -> str:
    text = unicodedata.normalize("NFC", title).casefold().replace('ё', 'е')
    if ',' in text:
        text = re.sub(r'(?<=\d),(?=\d)', '.', text)
    if '"' in text or '″' in text:
        # A quoted model can end in digits. Protect balanced name quotes
        # before converting standalone size marks, including fractional inches.
        text = re.sub(r'(?<!\w)"([^\s"][^"\n]*)"', r'«\1»', text)
        text = re.sub(r'(?<!\w)(\d+(?:\.\d+)?)\s*["″]', r'\1inch ', text)
    # Cyrillic а in a model suffix (Phone 3А), not a Cyrillic word or unit.
    if 'а' in text:
        text = re.sub(r'(?<=\d)а\b', 'a', text)
    if 'х' in text or 'x' in text or '×' in text or '*' in text:
        text = DIMENSION.sub('×', text)
    text = MEASURE.sub(measure, text)
    if '/' in text:
        text = re.sub(r'\s*/\s*', '/', text)
    text = WORD.sub(lambda m: SYNONYMS.get(m[0], m[0]), text)
    return ' '.join(text.split())
