"""Use original searches and compare capacity and colour with cards from the merchant."""
import os
import time
from browser import scenario,sync_playwright

checks = ['iphone 16 128','iphone 16 256','iphone 16 128gb розовый','iphone 16 128 белый','Apple iPhone 16','iphone']
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for i,q in enumerate(checks):
        os.environ['REVIEW_CAPTURE'] = 'phone-details-' + str(i)
        scenario(b,390 if i%2 else 1366,['technobar'],q,sort=True)
        time.sleep(2)
    b.close()
