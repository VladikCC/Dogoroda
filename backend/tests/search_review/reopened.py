"""Recovered storefronts and other adapters sharing the updated feed."""
import os
from browser import scenario, sync_playwright

checks = [
    ('texnomir','Samsung'), ('kseon','HP'), ('naskidke','холодильник'),
    ('texnomir','Apple iPhone 13'), ('kseon','CF233A'), ('naskidke','чайник'),
    ('texnomir','наушники'), ('kseon','принтер'), ('texnomir','Canon EOS'),
    ('kseon','картридж HP 33A'), ('teono','Samsung'), ('tecno','Xiaomi'), ('timeshop','Casio'),
]
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for i,(shop,q) in enumerate(checks):
        os.environ['REVIEW_CAPTURE'] = 'reopened-' + str(i)
        result = scenario(b,390 if i%2 else 1366,[shop],q,sort=True)
        if shop == 'naskidke':
            assert not result['sizes'] and result['best'] is None
    b.close()
