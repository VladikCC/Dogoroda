"""Last pass after verifying stock and brand semantics."""
import os
from browser import scenario, sync_playwright
checks=[('kseon','HP'),('tecno','Samsung'),('timeshop','Bosch'),('texnomir','Samsung'),
        ('kseon','CF233A'),('teono','Bosch'),('texnomir','Apple iPhone 13'),
        ('kseon','Картридж HP 33A'),('tecno','WW70AGAS22AELD'),('timeshop','Casio')]
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for i,(shop,q) in enumerate(checks):
        os.environ['REVIEW_CAPTURE'] = 'final-stock-' + str(i)
        scenario(b,1366 if i%2 else 390,[shop],q,sort=True)
    b.close()
