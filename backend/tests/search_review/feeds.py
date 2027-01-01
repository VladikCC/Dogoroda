"""Log prices and duplicate evidence *before* save_offers. No session or URL parameters."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from html import unescape
import gzip
import json
import os
import sys
import time
from corpus import RAW, OUT, read

assert str(RAW / 'pgsocket') in os.environ['DATABASE_URL']
import parsers
from parsers import offers

save = offers.save_offers
folder = RAW / 'net/feeds'
folder.mkdir(exist_ok=True)
plan = defaultdict(dict)
for n, q, s, t, _, _, _, category, _ in read('trace', OUT):
    if category == 'price_or_url_or_duplicate':
        plan[s].setdefault(q, len(plan[s]))


def observe(shop, base, query, items, fuzzy, inaccuracy):
    items = list(items)
    records, seen = [], set()
    for item in items:
        url = offers.shop_url(base, unescape(item.url or ''), product=True)
        amount = offers.normalize_byn_price(str(item.price))
        records.append([unescape(item.title or '').strip(), str(item.price), amount, bool(url), url in seen])
        if amount and url:
            seen.add(url)
    rows = save(shop, base, query, items, fuzzy, inaccuracy)
    with gzip.open(folder / f'{shop}-{plan[shop][query]}.json.gz', 'wt') as f:
        json.dump([shop, query, records, [r.title for r in rows]], f, ensure_ascii=False)
    return rows


for module in list(sys.modules.values()):
    if getattr(module, '__name__', '').startswith('parsers.') and getattr(module, 'save_offers', None) is save:
        module.save_offers = observe


def run(s):
    for query, n in plan[s].items():
        if not (folder / f'{s}-{n}.json.gz').exists():
            try:
                parsers.SHOP_PARSERS[s](query)
            except Exception as e:
                print(s, n, type(e).__name__)
            time.sleep(2)


with ThreadPoolExecutor(4) as pool:
    list(pool.map(run, plan))
