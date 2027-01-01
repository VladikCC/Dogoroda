"""Alternate searches after empty and timed-out responses. Skip unreachable and rate-limited sites."""
import os
from browser import scenario,sync_playwright

checks=[
    ('4mobile','Рулетка DUKA Smart'), ('4play','playstation'),('digitalhouse','Roblox на Xbox'),
    ('foxstore','Xiaomi Redmi Note'),('ladybug','8500G'),('mamashop','шампунь'),
    ('mobistock','iPhone 14 Pro'),('mobistore','Apple iPhone 18'),('mypc','ASUS'),
    ('naskidke','пылесос'),('optizona','SHS-ART110'),('stmg','Люкс 25кг Штукатурка'),
    ('zasvetom','торшер'),('mydevice','PlayStation'),('igromaster','Монополия'),
    ('7d','Cybex'),('gamestore','Nintendo'),('hobbygames','Каркассон')
]
os.environ['REVIEW_CAPTURE']='retry-site'
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for i,(shop,q) in enumerate(checks):
        scenario(browser,390 if i%2 else 1366,[shop],q,sort=i>=12)
    browser.close()
